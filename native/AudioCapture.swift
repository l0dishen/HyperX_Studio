
import Foundation
import ScreenCaptureKit
import CoreMedia

@main
struct AudioCaptureHelper {
    static func main() async {
        do {
            let content = try await SCShareableContent.current

            // Use an available display for system-audio capture
            guard let display = content.displays.first else {
                print("No display available")
                return
            }

            let filter = SCContentFilter(
                display: display,
                excludingWindows: []
            )

            let config = SCStreamConfiguration()

            // Capture system audio, not microphone audio
            config.capturesAudio = true
            config.excludesCurrentProcessAudio = false

            let stream = SCStream(
                filter: filter,
                configuration: config,
                delegate: nil
            )

            let handler = AudioStreamHandler()

            try stream.addStreamOutput(
                handler,
                type: .audio,
                sampleHandlerQueue: DispatchQueue(
                    label: "hyperx.audio.capture"
                )
            )

            try await stream.startCapture()


            while true {
                try await Task.sleep(for: .seconds(1))
            }


            try await stream.stopCapture()


        } catch {
            print("Audio capture error: \(error)")
        }
    }
}
