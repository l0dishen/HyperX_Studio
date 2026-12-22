import Foundation
import CoreMedia
import CoreVideo
import ScreenCaptureKit

@main
struct ScreenCaptureHelper {
    static func main() async {
        do {
            let displays = try await SCShareableContent.current.displays

            // Listing is a separate command so stdout can remain binary during capture.
            if CommandLine.arguments.contains("--list") {
                for (index, display) in displays.enumerated() {
                    print("\(index + 1): \(display.width)x\(display.height) (ID \(display.displayID))")
                }
                return
            }

            guard CommandLine.arguments.count == 3,
                  CommandLine.arguments[1] == "--display-id",
                  let displayID = UInt32(CommandLine.arguments[2]),
                  let display = displays.first(where: { $0.displayID == displayID }) else {
                fputs("Usage: screen_capture --list | --display-id NUMBER\n", stderr)
                return
            }

            let filter = SCContentFilter(display: display, excludingWindows: [])
            let config = SCStreamConfiguration()
            config.width = 320
            config.height = 180
            config.pixelFormat = kCVPixelFormatType_32BGRA
            config.minimumFrameInterval = CMTime(value: 1, timescale: 30)
            config.queueDepth = 3
            config.showsCursor = false

            let stream = SCStream(filter: filter, configuration: config, delegate: nil)
            let handler = ScreenStreamHandler()
            try stream.addStreamOutput(
                handler,
                type: .screen,
                sampleHandlerQueue: DispatchQueue(label: "hyperx.screen.capture")
            )
            try await stream.startCapture()

            // Keep the process alive until Python stops it.
            while !Task.isCancelled {
                try await Task.sleep(for: .seconds(1))
            }
            try await stream.stopCapture()
        } catch {
            fputs("ScreenCaptureKit error: \(error)\n", stderr)
        }
    }
}
