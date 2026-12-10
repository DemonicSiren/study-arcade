import Foundation
import SwiftUI

/// Settings, progress and content for the watch. Everything is saved in UserDefaults
/// on the watch, except the content file, which lives in Documents.
@MainActor
final class Study: ObservableObject {
    static let shared = Study()
    private let d = UserDefaults.standard

    @Published var content: WatchContent?

    // ── Settings (the spec's list) ──
    @Published var systems: Set<String> { didSet { d.set(Array(systems), forKey: "systems") } }
    @Published var perRound: Int { didSet { d.set(perRound, forKey: "perRound") } }
    @Published var popPerDay: Int { didSet { d.set(popPerDay, forKey: "popPerDay"); Notifier.shared.reschedule() } }
    @Published var quietStart: Int { didSet { d.set(quietStart, forKey: "quietStart"); Notifier.shared.reschedule() } }
    @Published var quietEnd: Int { didSet { d.set(quietEnd, forKey: "quietEnd"); Notifier.shared.reschedule() } }
    @Published var reminderHour: Int { didSet { d.set(reminderHour, forKey: "reminderHour"); Notifier.shared.reschedule() } } // -1 = off
    @Published var examDate: Date? { didSet { d.set(examDate, forKey: "examDate") } }
    @Published var largeText: Bool { didSet { d.set(largeText, forKey: "largeText") } }
    @Published var highContrast: Bool { didSet { d.set(highContrast, forKey: "highContrast") } }

    // ── Progress ──
    /// arcadeKey → times missed. Shown in 📤 My misses and sent to the iPhone for the arcade's import box.
    @Published var misses: [String: Int] { didSet { d.set(misses, forKey: "misses") } }
    /// Weak spots: arcadeKey → correct answers in a row while practising it. Leaves at 2.
    @Published var weak: [String: Int] { didSet { d.set(weak, forKey: "weak") } }
    @Published var xp: Int { didSet { d.set(xp, forKey: "xp") } }
    @Published var roundsToday: Int { didSet { d.set(roundsToday, forKey: "roundsToday") } }
    private var roundsDay: String { didSet { d.set(roundsDay, forKey: "roundsDay") } }

    /// True between Start and End session; drives the idle nudge.
    @Published var inSession = false

    private init() {
        systems = Set(d.stringArray(forKey: "systems") ?? [])
        perRound = d.object(forKey: "perRound") as? Int ?? 10
        popPerDay = d.object(forKey: "popPerDay") as? Int ?? 3
        quietStart = d.object(forKey: "quietStart") as? Int ?? 22
        quietEnd = d.object(forKey: "quietEnd") as? Int ?? 8
        reminderHour = d.object(forKey: "reminderHour") as? Int ?? 19
        examDate = d.object(forKey: "examDate") as? Date
        largeText = d.bool(forKey: "largeText")
        highContrast = d.bool(forKey: "highContrast")
        misses = d.dictionary(forKey: "misses") as? [String: Int] ?? [:]
        weak = d.dictionary(forKey: "weak") as? [String: Int] ?? [:]
        xp = d.integer(forKey: "xp")
        roundsToday = d.integer(forKey: "roundsToday")
        roundsDay = d.string(forKey: "roundsDay") ?? ""
        content = ContentFile.load()
    }

    func reloadContent() { content = ContentFile.load(); Notifier.shared.reschedule() }

    // ── Content filtered by the chosen systems ──
    private func inScope(_ s: String?) -> Bool { systems.isEmpty || systems.contains(s ?? "") }
    var questions: [Question] { (content?.allQuestions ?? []).filter { inScope($0.system) } }
    var popQuiz: [Question] { (content?.popQuiz ?? content?.allQuestions ?? []).filter { inScope($0.system) } }
    var cards: [Flashcard] { (content?.flashcards ?? []).filter { inScope($0.system) } }
    var priority: [Question] { (content?.priority ?? []).filter { inScope($0.system) } }
    var acronyms: [Acronym] { content?.acronyms ?? [] }
    var labs: [Lab] { content?.labDrill ?? [] }
    var weakQuestions: [Question] {
        let all = (content?.allQuestions ?? []) + (content?.priority ?? [])
        var seen = Set<String>()
        return all.filter { weak[$0.key] != nil && seen.insert($0.key).inserted }
    }
    var weakCards: [Flashcard] { (content?.flashcards ?? []).filter { weak[$0.key] != nil } }

    /// Same acronym all day, a new one tomorrow.
    var acronymOfTheDay: Acronym? {
        guard !acronyms.isEmpty else { return nil }
        let day = Calendar.current.ordinality(of: .day, in: .era, for: Date()) ?? 0
        return acronyms[day % acronyms.count]
    }

    // ── Recording answers ──
    func record(key: String, correct: Bool, practisingWeak: Bool = false) {
        if correct {
            if practisingWeak, let n = weak[key] {
                if n + 1 >= 2 { weak[key] = nil } else { weak[key] = n + 1 }
            }
        } else {
            misses[key, default: 0] += 1
            weak[key] = 0
        }
    }

    func finishRound() {
        let today = Self.dayString(Date())
        if roundsDay != today { roundsDay = today; roundsToday = 0 }
        roundsToday += 1
    }

    var roundsDoneToday: Int { roundsDay == Self.dayString(Date()) ? roundsToday : 0 }

    // ── Exam countdown and daily mini goal ──
    var daysLeft: Int? {
        guard let exam = examDate else { return nil }
        let cal = Calendar.current
        return cal.dateComponents([.day], from: cal.startOfDay(for: Date()), to: cal.startOfDay(for: exam)).day
    }
    /// 2 rounds a day; 1 on exam day so it stays a warm-up.
    var dailyGoal: Int { daysLeft == 0 ? 1 : 2 }

    /// The list the arcade's "Bring in misses from the watch" box reads: one arcadeKey per line.
    var missesExport: String { misses.keys.sorted().joined(separator: "\n") }

    func clearMisses() { misses = [:] }

    // ── Quiet hours ──
    func isQuiet(hour h: Int) -> Bool {
        quietStart > quietEnd ? (h >= quietStart || h < quietEnd) : (h >= quietStart && h < quietEnd)
    }

    static func dayString(_ date: Date) -> String {
        let f = DateFormatter(); f.dateFormat = "yyyy-MM-dd"; f.locale = Locale(identifier: "en_US_POSIX")
        return f.string(from: date)
    }
}
