import SwiftUI
import WatchKit

@main
struct StudyArcadeWatchApp: App {
    @StateObject private var study = Study.shared
    init() {
        Link.shared.start()
        Notifier.shared.start()
    }
    var body: some Scene {
        WindowGroup {
            NavigationStack { HomeView() }
                .environmentObject(study)
                .dynamicTypeSize(study.largeText ? .xxLarge : .large)
                .tint(study.highContrast ? Color.yellow : Color.accentColor)
        }
    }
}

/// Call on every answer or card tap: haptic + re-arm the idle nudge.
@MainActor func tapped(_ type: WKHapticType? = nil) {
    if let type { WKInterfaceDevice.current().play(type) }
    Notifier.shared.armNudge()
}

struct HomeView: View {
    @EnvironmentObject var study: Study

    var body: some View {
        List {
            if study.content == nil {
                Text("Open Study Arcade on your iPhone and choose your watch-content.json file.")
                    .font(.footnote)
            } else {
                countdown
                Section {
                    NavigationLink("❓ Quiz") { QuizView(title: "Quiz", pool: study.questions, count: study.perRound) }
                    NavigationLink("🃏 Flashcards") { CardsView(pool: study.cards, weakMode: false) }
                    NavigationLink("🎯 Weak spots (\(study.weak.count))") { WeakView() }
                    NavigationLink("🚨 Priority flash") { QuizView(title: "Priority", pool: study.priority, count: 1) }
                    NavigationLink("🔤 Acronym of the day") { AcronymView() }
                    NavigationLink("🧪 Lab drill") { LabView() }
                    NavigationLink("⏱️ 10-min sprint") { SprintView() }
                }
                Section {
                    sessionButton
                    NavigationLink("📤 My misses (\(study.misses.count))") { MissesView() }
                }
            }
            NavigationLink("⚙️ Settings") { SettingsView() }
        }
        .navigationTitle("Study Arcade")
    }

    @ViewBuilder private var countdown: some View {
        VStack(alignment: .leading, spacing: 2) {
            if let left = study.daysLeft, left >= 0 {
                Text(left == 0 ? "📅 Exam day!" : "📅 \(left) day\(left == 1 ? "" : "s") to go").font(.headline)
            }
            let done = study.roundsDoneToday, goal = study.dailyGoal
            Text(done >= goal ? "🏆 Goal done: \(done) rounds" : "Today: \(done) of \(goal) rounds")
                .font(.footnote).foregroundStyle(done >= goal ? .green : .secondary)
            Text("⭐ \(study.xp) XP").font(.footnote).foregroundStyle(.secondary)
        }
    }

    private var sessionButton: some View {
        Button(study.inSession ? "⏹ End session" : "▶️ Start session") {
            study.inSession.toggle()
            if study.inSession { Notifier.shared.armNudge() } else { Notifier.shared.cancelNudge() }
        }
        .foregroundStyle(study.inSession ? .red : .green)
    }
}

// ── Quiz: shuffled choices, feedback with the why, score at the end ──
struct QuizView: View {
    @EnvironmentObject var study: Study
    let title: String
    var weakMode = false
    @State private var items: [Question]
    @State private var i = 0
    @State private var order: [Int] = []
    @State private var picked: Int?
    @State private var right = 0

    init(title: String, pool: [Question], count: Int, weakMode: Bool = false) {
        self.title = title
        self.weakMode = weakMode
        _items = State(initialValue: pool.picked(count))
    }

    var body: some View {
        ScrollView {
            if items.isEmpty {
                Text("Nothing here yet. Check ⚙️ Settings › Systems.").font(.footnote)
            } else if i >= items.count {
                VStack(spacing: 8) {
                    Text("\(right) / \(items.count)").font(.title2.bold())
                    Text(right == items.count ? "🏆 Perfect!" : right * 2 >= items.count ? "👍 Nice work" : "💪 Keep going")
                }
                .onAppear { study.finishRound() }
            } else {
                question(items[i])
            }
        }
        .navigationTitle(items.isEmpty || i >= items.count ? title : "\(i + 1)/\(items.count)")
    }

    @ViewBuilder private func question(_ q: Question) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(q.question).font(.body)
            ForEach(order.isEmpty ? Array(q.choices.indices) : order, id: \.self) { c in
                Button { answer(q, c) } label: {
                    Text(q.choices[c]).frame(maxWidth: .infinity, alignment: .leading)
                }
                .tint(color(q, c))
                .disabled(picked != nil)
            }
            if let p = picked {
                let ok = p == (q.correctIndex ?? 0)
                Text(ok ? "✅ Right!" : "❌ It's: \(q.correct)").font(.headline)
                if let why = q.why, !why.isEmpty { Text("💡 \(why)").font(.footnote) }
                Button("Next ›") { next() }.buttonStyle(.borderedProminent)
            }
        }
        .onAppear { if order.isEmpty { order = Array(q.choices.indices).shuffled() } }
    }

    private func color(_ q: Question, _ c: Int) -> Color? {
        guard let p = picked else { return nil }
        if c == (q.correctIndex ?? 0) { return .green }
        return c == p ? .red : nil
    }

    private func answer(_ q: Question, _ c: Int) {
        let ok = c == (q.correctIndex ?? 0)
        picked = c
        if ok { right += 1; study.xp += 10 }
        study.record(key: q.key, correct: ok, practisingWeak: weakMode)
        tapped(ok ? .success : .failure)
    }

    private func next() {
        picked = nil
        i += 1
        order = i < items.count ? Array(items[i].choices.indices).shuffled() : []
        tapped()
    }
}

// ── Flashcards: tap to flip, then Again / Got it ──
struct CardsView: View {
    @EnvironmentObject var study: Study
    let weakMode: Bool
    @State private var cards: [Flashcard]
    @State private var flipped = false
    @State private var got = 0
    @State private var seen = 0

    init(pool: [Flashcard], weakMode: Bool) {
        self.weakMode = weakMode
        _cards = State(initialValue: pool.picked(Study.shared.perRound))
    }

    var body: some View {
        ScrollView {
            if let card = cards.first {
                VStack(spacing: 8) {
                    Button { flipped.toggle(); tapped(.click) } label: {
                        Text(flipped ? card.back : card.front)
                            .font(flipped ? .body : .headline)
                            .frame(maxWidth: .infinity, minHeight: 80)
                    }
                    if flipped {
                        HStack {
                            Button("Again") { mark(card, ok: false) }.tint(.orange)
                            Button("Got it") { mark(card, ok: true) }.tint(.green)
                        }
                    } else {
                        Text("Tap the card to flip").font(.footnote).foregroundStyle(.secondary)
                    }
                }
            } else if seen > 0 {
                VStack(spacing: 6) {
                    Text("🃏 Done!").font(.title3.bold())
                    Text("\(got) got on the first try")
                }
                .onAppear { study.finishRound() }
            } else {
                Text("No cards here. Check ⚙️ Settings › Systems.").font(.footnote)
            }
        }
        .navigationTitle(cards.isEmpty ? "Cards" : "\(cards.count) left")
    }

    private func mark(_ card: Flashcard, ok: Bool) {
        let first = !card.id.hasSuffix("#again")
        cards.removeFirst()
        if ok {
            if first { got += 1 }
            study.xp += 2
        } else {
            // Comes back at the end of the round.
            var again = card; again.id = card.id.hasSuffix("#again") ? card.id : card.id + "#again"
            cards.append(again)
        }
        if first || ok { study.record(key: card.key, correct: ok, practisingWeak: weakMode) }
        seen += 1
        flipped = false
        tapped(ok ? .success : .retry)
    }
}

// ── Weak spots: questions and cards you missed. Each leaves after 2 correct in a row. ──
struct WeakView: View {
    @EnvironmentObject var study: Study
    var body: some View {
        List {
            if study.weak.isEmpty {
                Text("No weak spots yet. Misses from any mode land here.").font(.footnote)
            } else {
                NavigationLink("❓ Questions (\(study.weakQuestions.count))") {
                    QuizView(title: "Weak spots", pool: study.weakQuestions, count: study.perRound, weakMode: true)
                }
                NavigationLink("🃏 Cards (\(study.weakCards.count))") { CardsView(pool: study.weakCards, weakMode: true) }
                Text("Get one right twice and it leaves the list.").font(.footnote).foregroundStyle(.secondary)
            }
        }
        .navigationTitle("Weak spots")
    }
}

// ── Acronym of the day ──
struct AcronymView: View {
    @EnvironmentObject var study: Study
    @State private var shown = false
    var body: some View {
        ScrollView {
            if let a = study.acronymOfTheDay {
                VStack(spacing: 8) {
                    Text(a.term).font(.title2.bold())
                    if shown { Text(a.meaning).multilineTextAlignment(.center) }
                    else { Button("Show meaning") { shown = true; tapped(.click) } }
                }
            } else {
                Text("No acronyms in your file.").font(.footnote)
            }
        }
        .navigationTitle("Acronym")
    }
}

// ── Lab drill: a value, then Low / Normal / High ──
struct LabView: View {
    @EnvironmentObject var study: Study
    @State private var lab: Lab?
    @State private var value = 0.0
    @State private var answer: String?
    @State private var round = 0
    @State private var right = 0
    private let rounds = 5

    var body: some View {
        ScrollView {
            if round >= rounds {
                VStack { Text("\(right) / \(rounds)").font(.title2.bold()); Text("🧪 Lab drill done") }
                    .onAppear { study.finishRound() }
            } else if let lab {
                VStack(spacing: 6) {
                    Text(lab.name).font(.headline)
                    Text("\(lab.format(value)) \(lab.unit ?? "")").font(.title2.monospacedDigit())
                    if let a = answer {
                        Text(a == truth ? "✅ \(truth)" : "❌ It's \(truth)").font(.headline)
                        Text("Normal \(lab.format(lab.low))–\(lab.format(lab.high)) \(lab.unit ?? "")").font(.footnote)
                        if let note = lab.note, !note.isEmpty { Text(note).font(.footnote).foregroundStyle(.secondary) }
                        Button("Next ›") { newValue() }.buttonStyle(.borderedProminent)
                    } else {
                        ForEach(["Low", "Normal", "High"], id: \.self) { choice in
                            Button(choice) { pick(choice) }
                        }
                    }
                }
            } else {
                Text("No labs in your file.").font(.footnote)
            }
        }
        .navigationTitle(round < rounds ? "Lab \(round + 1)/\(rounds)" : "Lab drill")
        .onAppear { if lab == nil { newValue(first: true) } }
    }

    private var truth: String {
        guard let lab else { return "" }
        let v = (value * pow(10, Double(lab.decimals))).rounded() / pow(10, Double(lab.decimals))
        return v < lab.low ? "Low" : v > lab.high ? "High" : "Normal"
    }

    private func pick(_ choice: String) {
        answer = choice
        let ok = choice == truth
        if ok { right += 1; study.xp += 5 }
        tapped(ok ? .success : .failure)
    }

    private func newValue(first: Bool = false) {
        if !first { round += 1 }
        answer = nil
        guard let l = study.labs.randomElement() else { lab = nil; return }
        lab = l
        let span = l.high - l.low
        switch Int.random(in: 0..<3) {
        case 0: value = l.low - Double.random(in: 0.1...0.6) * span   // low
        case 1: value = Double.random(in: l.low...l.high)               // normal
        default: value = l.high + Double.random(in: 0.1...0.6) * span  // high
        }
        if !first { tapped() }
    }
}

// ── 10-minute sprint with a haptic at the break ──
struct SprintView: View {
    @EnvironmentObject var study: Study
    @State private var begun = Date()
    @State private var end: Date?
    @State private var onBreak = false
    private let length: TimeInterval = 600

    var body: some View {
        VStack(spacing: 8) {
            if onBreak {
                Text("☕").font(.largeTitle)
                Text("Break! Stand up and stretch.").multilineTextAlignment(.center)
                Button("Another sprint") { begin() }
            } else if let end {
                Text(timerInterval: begun...max(begun, end), countsDown: true).font(.title.monospacedDigit())
                NavigationLink("❓ Quiz while it runs") { QuizView(title: "Sprint", pool: study.questions, count: study.perRound) }
                Button("Stop", role: .destructive) { stop() }
            } else {
                Text("10 minutes of focus, then a break.").multilineTextAlignment(.center)
                Button("▶️ Start") { begin() }.buttonStyle(.borderedProminent)
            }
        }
        .navigationTitle("Sprint")
        .task(id: end) {
            guard let end else { return }
            let wait = end.timeIntervalSinceNow
            if wait > 0 { try? await Task.sleep(nanoseconds: UInt64(wait * 1_000_000_000)) }
            guard !Task.isCancelled, self.end == end else { return }
            WKInterfaceDevice.current().play(.notification)
            onBreak = true
            self.end = nil
            study.finishRound()
        }
    }

    private func begin() {
        onBreak = false
        begun = Date()
        end = begun.addingTimeInterval(length)
        Notifier.shared.scheduleSprintEnd(after: length)   // still buzzes if the screen turns off
        tapped(.start)
    }

    private func stop() {
        end = nil
        Notifier.shared.cancelSprint()
        tapped(.stop)
    }
}

// ── 📤 My misses: send the arcadeKey list to the iPhone for the arcade's import box ──
struct MissesView: View {
    @EnvironmentObject var study: Study
    @ObservedObject private var link = Link.shared
    @State private var confirmClear = false

    var body: some View {
        List {
            if study.misses.isEmpty {
                Text("No misses yet.").font(.footnote)
            } else {
                Button("📲 Send to iPhone") { link.sendMisses(study.missesExport) }
                if !link.status.isEmpty { Text(link.status).font(.footnote) }
                ForEach(study.misses.sorted { $0.value > $1.value }, id: \.key) { item in
                    Text("\(item.value)× \(item.key)").font(.footnote).lineLimit(3)
                }
                Button("Clear list", role: .destructive) { confirmClear = true }
            }
        }
        .navigationTitle("My misses")
        .confirmationDialog("Clear all misses?", isPresented: $confirmClear) {
            Button("Clear", role: .destructive) { study.clearMisses() }
        }
    }
}

// ── Settings ──
struct SettingsView: View {
    @EnvironmentObject var study: Study

    var body: some View {
        Form {
            Section("Systems") {
                Toggle("All systems", isOn: Binding(get: { study.systems.isEmpty }, set: { if $0 { study.systems = [] } }))
                ForEach(study.content?.systems ?? [], id: \.self) { s in
                    Toggle(s, isOn: Binding(
                        get: { study.systems.contains(s) },
                        set: { on in if on { study.systems.insert(s) } else { study.systems.remove(s) } }))
                }
            }
            Section("Rounds") {
                Picker("Per round", selection: $study.perRound) { ForEach([5, 10, 15, 20], id: \.self) { Text("\($0)").tag($0) } }
                Stepper("Pop quizzes: \(study.popPerDay)/day", value: $study.popPerDay, in: 0...5)
            }
            Section("Reminders") {
                Picker("Daily reminder", selection: $study.reminderHour) {
                    Text("Off").tag(-1)
                    ForEach(6..<23, id: \.self) { Text(hourName($0)).tag($0) }
                }
                Picker("Quiet from", selection: $study.quietStart) { ForEach(0..<24, id: \.self) { Text(hourName($0)).tag($0) } }
                Picker("Quiet until", selection: $study.quietEnd) { ForEach(0..<24, id: \.self) { Text(hourName($0)).tag($0) } }
            }
            Section("Exam") {
                DatePicker("Exam date", selection: Binding(
                    get: { study.examDate ?? Date() },
                    set: { study.examDate = $0 }), displayedComponents: .date)
                if study.examDate != nil { Button("Clear exam date") { study.examDate = nil } }
            }
            Section("Display") {
                Toggle("Large text", isOn: $study.largeText)
                Toggle("High contrast", isOn: $study.highContrast)
            }
        }
        .navigationTitle("Settings")
    }

    private func hourName(_ h: Int) -> String {
        let f = DateFormatter(); f.dateFormat = "h a"
        return f.string(from: Calendar.current.date(bySettingHour: h, minute: 0, second: 0, of: Date()) ?? Date())
    }
}
