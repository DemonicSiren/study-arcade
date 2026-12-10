import SwiftUI
import UniformTypeIdentifiers

@main
struct StudyArcadePhoneApp: App {
    init() { Link.shared.start() }
    var body: some Scene { WindowGroup { PhoneView() } }
}

/// The iPhone side only moves files: pick watch-content.json, send it to the watch,
/// and copy the watch's misses back out for the arcade.
struct PhoneView: View {
    @ObservedObject private var link = Link.shared
    @State private var content = ContentFile.load()
    @State private var picking = false
    @State private var error = ""
    @State private var copied = false

    var body: some View {
        NavigationStack {
            List {
                Section("1. Your study content") {
                    if let c = content {
                        Label("\(c.allQuestions.count) questions · \(c.flashcards?.count ?? 0) cards · \(c.acronyms?.count ?? 0) acronyms", systemImage: "checkmark.circle.fill")
                            .foregroundStyle(.green)
                        if let src = c.source { Text(src).font(.footnote).foregroundStyle(.secondary) }
                    } else {
                        Text("Pick the watch-content.json file exported from your Study Arcade.")
                            .foregroundStyle(.secondary)
                    }
                    Button { picking = true } label: { Label(content == nil ? "Choose file…" : "Replace file…", systemImage: "doc.badge.plus") }
                    if !error.isEmpty { Text(error).foregroundStyle(.red).font(.footnote) }
                }

                Section("2. Send to Apple Watch") {
                    Button { link.sendContent() } label: { Label("Send to watch", systemImage: "applewatch") }
                        .disabled(content == nil)
                    if !link.status.isEmpty { Text(link.status).font(.footnote) }
                }

                Section {
                    if link.missesFromWatch.isEmpty {
                        Text("On the watch, open 📤 My misses and tap Send to iPhone.").foregroundStyle(.secondary)
                    } else {
                        Text("\(link.missesFromWatch.split(separator: "\n").count) missed items from the watch")
                        Button {
                            UIPasteboard.general.string = link.missesFromWatch
                            copied = true
                        } label: { Label(copied ? "Copied" : "Copy for the arcade", systemImage: copied ? "checkmark" : "doc.on.doc") }
                    }
                } header: { Text("3. Misses → arcade") } footer: {
                    Text("In your arcade: 🎯 Game Plan › ⌚ Study on your watch › 📥 Bring in misses from the watch. Paste and tap Add.")
                }

                Section("Your privacy") {
                    Text("Your content stays on this iPhone and your watch. The app has no account, no server and no tracking.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
            }
            .navigationTitle("⌚ Study Arcade")
            .fileImporter(isPresented: $picking, allowedContentTypes: [.json]) { result in
                switch result {
                case .success(let url):
                    let scoped = url.startAccessingSecurityScopedResource()
                    defer { if scoped { url.stopAccessingSecurityScopedResource() } }
                    do {
                        content = try ContentFile.install(from: url)
                        error = ""
                        link.sendContent()
                    } catch {
                        self.error = "That file isn't a Study Arcade watch file (\(error.localizedDescription))."
                    }
                case .failure(let e):
                    error = e.localizedDescription
                }
            }
        }
    }
}
