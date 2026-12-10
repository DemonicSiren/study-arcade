import Foundation

// The watch-content.json format exported from a Study Arcade.
// Every list is optional so an older or smaller file still loads.

struct Question: Codable, Identifiable, Hashable {
    var id: String
    var system: String?
    var question: String
    var choices: [String]
    var correctIndex: Int?
    var why: String?
    var teacher: Bool?
    var arcadeKey: String?

    var correct: String {
        let i = correctIndex ?? 0
        return choices.indices.contains(i) ? choices[i] : (choices.first ?? "")
    }
    var key: String { arcadeKey ?? question }
}

struct Flashcard: Codable, Identifiable, Hashable {
    var id: String
    var system: String?
    var front: String
    var back: String
    var arcadeKey: String?
    var key: String { arcadeKey ?? front }
}

struct Acronym: Codable, Identifiable, Hashable {
    var id: String
    var term: String
    var meaning: String
}

struct Lab: Codable, Hashable {
    var name: String
    var low: Double
    var high: Double
    var unit: String?
    var note: String?

    /// Decimal places used by the range, so 7.35 shows as 7.41 and 60 as 72.
    var decimals: Int {
        func dp(_ v: Double) -> Int {
            let s = String(v)
            guard let dot = s.firstIndex(of: ".") else { return 0 }
            let tail = s[s.index(after: dot)...]
            return tail == "0" ? 0 : tail.count
        }
        return max(dp(low), dp(high))
    }
    func format(_ v: Double) -> String { String(format: "%.\(decimals)f", v) }
}

struct WatchContent: Codable {
    var version: Int?
    var source: String?
    var flashcards: [Flashcard]?
    var popQuiz: [Question]?
    var priority: [Question]?
    var acronyms: [Acronym]?
    var labDrill: [Lab]?
    var questionBank: [Question]?

    var allQuestions: [Question] { (questionBank?.isEmpty == false ? questionBank : popQuiz) ?? [] }

    /// Every system name, in the order it first appears.
    var systems: [String] {
        var seen = Set<String>(), out: [String] = []
        let names = (allQuestions.map { $0.system } + (flashcards ?? []).map { $0.system }).compactMap { $0 }
        for n in names where !seen.contains(n) { seen.insert(n); out.append(n) }
        return out
    }
}

/// Where the content file lives on each device. It is never bundled with the app,
/// so course material stays out of the source code.
enum ContentFile {
    static var url: URL {
        let dir = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        return dir.appendingPathComponent("watch-content.json")
    }

    static func load() -> WatchContent? {
        guard let data = try? Data(contentsOf: url) else { return nil }
        return try? JSONDecoder().decode(WatchContent.self, from: data)
    }

    /// Checks the file decodes, then replaces the saved copy.
    @discardableResult
    static func install(from source: URL) throws -> WatchContent {
        let data = try Data(contentsOf: source)
        let content = try JSONDecoder().decode(WatchContent.self, from: data)
        try data.write(to: url, options: .atomic)
        return content
    }
}

extension Array {
    /// Up to n items in random order.
    func picked(_ n: Int) -> [Element] { Array(shuffled().prefix(n)) }
}
