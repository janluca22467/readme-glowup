import AppKit
import CoreGraphics
import Foundation

let args = Array(CommandLine.arguments.dropFirst())

func windows() -> [[String: Any]] {
    let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
    return list.filter { ($0[kCGWindowLayer as String] as? Int) == 0 && (($0[kCGWindowBounds as String] as? [String: Double])?["Width"] ?? 0) > 80 }
}

func describe(_ w: [String: Any]) -> String {
    let b = w[kCGWindowBounds as String] as? [String: Double] ?? [:]
    let owner = w[kCGWindowOwnerName as String] as? String ?? "?"
    let name = w[kCGWindowName as String] as? String ?? ""
    let id = w[kCGWindowNumber as String] as? Int ?? 0
    return "\(id)\t\(owner)\t\(name)\t\(Int(b["X"] ?? 0)),\(Int(b["Y"] ?? 0)) \(Int(b["Width"] ?? 0))x\(Int(b["Height"] ?? 0))"
}

if args.isEmpty || args.first == "--help" {
    print("usage: capture_window.swift --list\n       capture_window.swift <app name> <out.png> [--title <text>] [--shadow] [--no-activate] [--allow-inactive]")
    exit(args.isEmpty ? 2 : 0)
}
if args.first == "--list" {
    windows().forEach { print(describe($0)) }
    exit(0)
}
guard args.count >= 2 else {
    FileHandle.standardError.write("need an app name and an output path\n".data(using: .utf8)!)
    exit(2)
}
let app = args[0].lowercased()
let output = args[1]
var title: String?
if let i = args.firstIndex(of: "--title"), i + 1 < args.count { title = args[i + 1].lowercased() }
let shadow = args.contains("--shadow")
let activate = !args.contains("--no-activate")

let match = windows().first { w in
    let owner = (w[kCGWindowOwnerName as String] as? String ?? "").lowercased()
    let name = (w[kCGWindowName as String] as? String ?? "").lowercased()
    return owner == app && (title == nil || name.contains(title!))
} ?? (title == nil ? windows().first { w in
    ((w[kCGWindowOwnerName as String] as? String ?? "").lowercased()).contains(app)
} : nil)
guard let window = match, let id = window[kCGWindowNumber as String] as? Int else {
    FileHandle.standardError.write("no on-screen window for \"\(args[0])\". Run with --list to see windows.\n".data(using: .utf8)!)
    exit(1)
}
if activate, let pid = window[kCGWindowOwnerPID as String] as? Int32, let running = NSRunningApplication(processIdentifier: pid) {
    var tries = 0
    while !running.isActive && tries < 4 {
        running.activate()
        if let bundle = running.bundleIdentifier {
            let script = Process()
            script.executableURL = URL(fileURLWithPath: "/usr/bin/osascript")
            script.arguments = ["-e", "tell application id \"\(bundle)\" to activate"]
            try? script.run()
            script.waitUntilExit()
        }
        Thread.sleep(forTimeInterval: 0.7)
        tries += 1
    }
    if !running.isActive {
        FileHandle.standardError.write("warning: \(running.localizedName ?? args[0]) did not become active, so the window may show gray traffic lights. Hide other apps and try again, or wrap a bare executable with wrap_app.py.\n".data(using: .utf8)!)
        if !args.contains("--allow-inactive") { exit(3) }
    }
    Thread.sleep(forTimeInterval: 0.3)
}
let task = Process()
task.executableURL = URL(fileURLWithPath: "/usr/sbin/screencapture")
task.arguments = (shadow ? [] : ["-o"]) + ["-x", "-l", String(id), output]
try task.run()
task.waitUntilExit()
if task.terminationStatus != 0 || !FileManager.default.fileExists(atPath: output) {
    FileHandle.standardError.write("screencapture failed. Grant Screen Recording to the terminal app in System Settings > Privacy & Security.\n".data(using: .utf8)!)
    exit(1)
}
print("\(output)\t\(describe(window))")
