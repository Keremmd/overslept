import SwiftUI
import WebKit

/// Hosts the bundled game page. Nothing is loaded from the network.
struct GameView: UIViewRepresentable {
    func makeCoordinator() -> Coordinator { Coordinator() }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.setURLSchemeHandler(context.coordinator, forURLScheme: Coordinator.scheme)
        config.userContentController.add(context.coordinator, name: "haptic")
        config.mediaTypesRequiringUserActionForPlayback = []
        config.allowsInlineMediaPlayback = true

        let web = WKWebView(frame: .zero, configuration: config)
        web.navigationDelegate = context.coordinator
        web.isOpaque = false
        web.backgroundColor = .clear
        web.scrollView.isScrollEnabled = false
        web.scrollView.bounces = false
        web.scrollView.contentInsetAdjustmentBehavior = .never
        web.allowsLinkPreview = false
        web.load(URLRequest(url: Coordinator.start))
        return web
    }

    func updateUIView(_ web: WKWebView, context: Context) {}

    @MainActor
    final class Coordinator: NSObject, WKURLSchemeHandler, WKScriptMessageHandler, WKNavigationDelegate {
        static let scheme = "overslept"
        static let start = URL(string: "overslept://game/index.html")!

        private let light = UIImpactFeedbackGenerator(style: .light)
        private let medium = UIImpactFeedbackGenerator(style: .medium)
        private let selection = UISelectionFeedbackGenerator()
        private let notice = UINotificationFeedbackGenerator()

        // MARK: Page

        func webView(_ webView: WKWebView, start task: any WKURLSchemeTask) {
            guard let url = task.request.url, url.path() == "/index.html",
                  let file = Bundle.main.url(forResource: "index", withExtension: "html"),
                  let data = try? Data(contentsOf: file)
            else {
                task.didFailWithError(URLError(.fileDoesNotExist))
                return
            }
            let headers = ["Content-Type": "text/html; charset=utf-8", "Content-Length": "\(data.count)"]
            task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: headers)!)
            task.didReceive(data)
            task.didFinish()
        }

        func webView(_ webView: WKWebView, stop task: any WKURLSchemeTask) {}

        /// iOS may drop the page while the app is in the background. Progress is saved, so start it again.
        func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
            webView.load(URLRequest(url: Self.start))
        }

        // MARK: Haptics

        func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
            switch message.body as? String {
            case "tick": selection.selectionChanged()
            case "light": light.impactOccurred()
            case "medium": medium.impactOccurred()
            case "success": notice.notificationOccurred(.success)
            case "warning": notice.notificationOccurred(.warning)
            default: break
            }
        }
    }
}
