import Foundation
import UserNotifications
import WatchKit

/// Local notifications on the watch. Nothing is sent over the internet.
///  • Pop quizzes: a few a day at random times outside quiet hours. Tap a choice right on the notification.
///  • Daily study reminder at a set hour.
///  • Idle nudge: 10 minutes after your last tap, only during a session.
///  • Sprint alarm: when a 10-minute sprint ends, even if the screen is off.
@MainActor
final class Notifier: NSObject, UNUserNotificationCenterDelegate {
    static let shared = Notifier()
    private let center = UNUserNotificationCenter.current()
    private let days = 7           // pop quizzes are planned a week ahead (iOS/watchOS keep at most 64 pending)
    static let nudgeId = "nudge", sprintId = "sprint", reminderId = "reminder"

    func start() {
        center.delegate = self
        center.requestAuthorization(options: [.alert, .sound]) { ok, _ in
            if ok { Task { @MainActor in self.reschedule() } }
        }
    }

    // ── Pop quizzes + daily reminder ──
    func reschedule() {
        let study = Study.shared
        center.getPendingNotificationRequests { pending in
            let old = pending.map(\.identifier).filter { $0.hasPrefix("pq-") || $0 == Self.reminderId }
            self.center.getDeliveredNotifications { delivered in
                // Quizzes already in Notification Center keep their answer buttons.
                let keep = delivered.compactMap { Self.category(for: $0.request.content) }
                Task { @MainActor in
                    self.center.removePendingNotificationRequests(withIdentifiers: old)
                    self.plan(study, keeping: keep)
                }
            }
        }
    }

    /// Rebuilds a quiz notification's buttons from what it carries.
    nonisolated static func category(for content: UNNotificationContent) -> UNNotificationCategory? {
        guard content.categoryIdentifier.hasPrefix("pq-"),
              let order = content.userInfo["order"] as? [Int],
              let choices = content.userInfo["choices"] as? [String] else { return nil }
        let actions = order.filter { choices.indices.contains($0) }
            .map { UNNotificationAction(identifier: "c\($0)", title: choices[$0], options: []) }
        return UNNotificationCategory(identifier: content.categoryIdentifier, actions: actions, intentIdentifiers: [])
    }

    private func plan(_ study: Study, keeping: [UNNotificationCategory] = []) {
        var categories = Set(keeping)
        categories.insert(UNNotificationCategory(identifier: Self.nudgeId, actions: [], intentIdentifiers: []))
        let stamp = Int(Date().timeIntervalSince1970)   // new ids each plan, so they never clash with delivered ones
        let pool = study.popQuiz
        let allowedHours = (0..<24).filter { !study.isQuiet(hour: $0) }
        let cal = Calendar.current

        if !pool.isEmpty, !allowedHours.isEmpty, study.popPerDay > 0 {
            for day in 0..<days {
                guard let date = cal.date(byAdding: .day, value: day, to: Date()) else { continue }
                // Spread the day's quizzes over different allowed hours.
                for (n, hour) in allowedHours.shuffled().prefix(study.popPerDay).enumerated() {
                    var when = cal.dateComponents([.year, .month, .day], from: date)
                    when.hour = hour; when.minute = Int.random(in: 0..<60)
                    guard let fire = cal.date(from: when), fire > Date() else { continue }
                    let q = pool.randomElement()!
                    let id = "pq-\(stamp)-\(day)-\(n)"
                    // Up to 4 choices as buttons, shuffled. The button id carries the choice's original index.
                    // Make sure the right answer is one of the 4.
                    var order = Array(q.choices.indices.shuffled().prefix(4))
                    let right = q.correctIndex ?? 0
                    if !order.contains(right), !order.isEmpty { order[Int.random(in: 0..<order.count)] = right }

                    let body = UNMutableNotificationContent()
                    body.title = "❓ Pop quiz"
                    body.body = q.question
                    body.sound = .default
                    body.categoryIdentifier = id
                    body.userInfo = ["key": q.key, "correct": right, "answer": q.correct, "why": q.why ?? "",
                                     "order": order, "choices": q.choices]
                    if let cat = Self.category(for: body) { categories.insert(cat) }
                    center.add(UNNotificationRequest(identifier: id, content: body,
                        trigger: UNCalendarNotificationTrigger(dateMatching: when, repeats: false)))
                }
            }
        }
        center.setNotificationCategories(categories)

        if study.reminderHour >= 0 {
            let body = UNMutableNotificationContent()
            body.title = "⌚ Study time"
            // A repeating notification keeps the same text every day, so no day count here.
            body.body = "Two quick rounds keep it fresh. Open Study Arcade."
            body.sound = .default
            center.add(UNNotificationRequest(identifier: Self.reminderId, content: body,
                trigger: UNCalendarNotificationTrigger(dateMatching: DateComponents(hour: study.reminderHour, minute: 0), repeats: true)))
        }
    }

    // ── Idle nudge: re-armed on every tap while a session is on ──
    func armNudge() {
        let study = Study.shared
        center.removePendingNotificationRequests(withIdentifiers: [Self.nudgeId])
        guard study.inSession else { return }
        let fire = Date().addingTimeInterval(600)
        guard !study.isQuiet(hour: Calendar.current.component(.hour, from: fire)) else { return }
        let body = UNMutableNotificationContent()
        body.title = "👋 Still with me?"
        body.body = "Tap in for 5 quick questions."
        body.sound = .default
        body.categoryIdentifier = Self.nudgeId
        center.add(UNNotificationRequest(identifier: Self.nudgeId, content: body,
            trigger: UNTimeIntervalNotificationTrigger(timeInterval: 600, repeats: false)))
    }

    func cancelNudge() { center.removePendingNotificationRequests(withIdentifiers: [Self.nudgeId]) }

    // ── Sprint alarm ──
    func scheduleSprintEnd(after seconds: TimeInterval) {
        let body = UNMutableNotificationContent()
        body.title = "☕ Break time"
        body.body = "Sprint done. Stand up, stretch, drink some water."
        body.sound = .default
        center.add(UNNotificationRequest(identifier: Self.sprintId, content: body,
            trigger: UNTimeIntervalNotificationTrigger(timeInterval: max(1, seconds), repeats: false)))
    }

    func cancelSprint() { center.removePendingNotificationRequests(withIdentifiers: [Self.sprintId]) }

    // ── Delegate ──
    nonisolated func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification) async -> UNNotificationPresentationOptions {
        [.banner, .sound]
    }

    nonisolated func userNotificationCenter(_ center: UNUserNotificationCenter, didReceive response: UNNotificationResponse) async {
        let info = response.notification.request.content.userInfo
        let action = response.actionIdentifier
        guard action.hasPrefix("c"), let picked = Int(action.dropFirst()),
              let key = info["key"] as? String, let correct = info["correct"] as? Int else { return }
        let answer = info["answer"] as? String ?? ""
        let why = info["why"] as? String ?? ""
        let right = picked == correct
        await MainActor.run {
            let study = Study.shared
            study.record(key: key, correct: right)
            if right { study.xp += 10 }
            WKInterfaceDevice.current().play(right ? .success : .failure)
        }
        // Answer and rationale as a follow-up notification.
        let body = UNMutableNotificationContent()
        body.title = right ? "✅ Right!" : "❌ It's: \(answer)"
        body.body = why
        try? await center.add(UNNotificationRequest(identifier: "ans-\(UUID().uuidString)", content: body, trigger: nil))
    }
}
