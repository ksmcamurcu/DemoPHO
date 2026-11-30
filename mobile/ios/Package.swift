// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "Keon",
    platforms: [.iOS(.v16)],
    products: [
        .library(name: "Keon", targets: ["Keon"])
    ],
    targets: [
        .target(name: "Keon", path: "Keon")
    ]
)
