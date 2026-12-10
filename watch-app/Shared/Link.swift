import Foundation
import WatchConnectivity

/// iPhone ⇄ watch link.
///  • iPhone → watch: the content file (WCSession file transfer; works even when the watch app is closed).
///  • watch → iPhone: the 📤 misses list, so it can be copied into the arcade's import box.
@MainActor
final class Link: NSObject, ObservableObject, WCSessionDelegate {
    static let shared = Link()
    @Published var status = ""
    /// On the iPhone: the latest misses list from the watch.
    @Published var missesFromWatch: String = UserDefaults.standard.string(forKey: "missesFromWatch") ?? ""

    func start() {
        guard WCSession.isSupported() else { status = "This device can't talk to a watch."; return }
        WCSession.default.delegate = self
        WCSession.default.activate()
    }

    #if os(iOS)
    func sendContent() {
        let s = WCSession.default
        guard s.activationState == .activated else { status = "Still connecting to the watch. Try again in a moment."; return }
        guard s.isPaired else { status = "No Apple Watch is paired with this iPhone."; return }
        guard s.isWatchAppInstalled else { status = "Install Study Arcade on the watch first (Watch app › Available Apps)."; return }
        s.outstandingFileTransfers.forEach { $0.cancel() }
        s.transferFile(ContentFile.url, metadata: ["kind": "content"])
        status = "Sending to the watch… keep both nearby."
    }
    #endif

    #if os(watchOS)
    func sendMisses(_ text: String) {
        guard WCSession.default.activationState == .activated else { status = "Not connected to the iPhone."; return }
        WCSession.default.transferUserInfo(["misses": text])
        status = "Sent. Open Study Arcade on your iPhone to copy it."
    }
    #endif

    // ── Delegate ──
    nonisolated func session(_ session: WCSession, activationDidCompleteWith state: WCSessionActivationState, error: Error?) {
        Task { @MainActor in if let error { self.status = error.localizedDescription } }
    }

    #if os(iOS)
    nonisolated func sessionDidBecomeInactive(_ session: WCSession) {}
    nonisolated func sessionDidDeactivate(_ session: WCSession) { session.activate() }

    nonisolated func session(_ session: WCSession, didFinish fileTransfer: WCSessionFileTransfer, error: Error?) {
        Task { @MainActor in self.status = error.map { "Didn't send: \($0.localizedDescription)" } ?? "✅ On your watch." }
    }

    nonisolated func session(_ session: WCSession, didReceiveUserInfo userInfo: [String: Any] = [:]) {
        guard let text = userInfo["misses"] as? String else { return }
        Task { @MainActor in
            self.missesFromWatch = text
            UserDefaults.standard.set(text, forKey: "missesFromWatch")
        }
    }
    #endif

    #if os(watchOS)
    nonisolated func session(_ session: WCSession, didReceive file: WCSessionFile) {
        // The file is deleted when this method returns, so copy it now.
        do {
            try ContentFile.install(from: file.fileURL)
            Task { @MainActor in
                Study.shared.reloadContent()
                self.status = "✅ New content loaded."
            }
        } catch {
            Task { @MainActor in self.status = "That file didn't load: \(error.localizedDescription)" }
        }
    }
    #endif
}
