import os

def create_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {path}")

workspace = r"C:\Users\User\Documents\angel vision"
mobile_root = os.path.join(workspace, "apps", "mobile")

# pubspec.yaml
pubspec_yaml = """name: angel_vision_mobile
description: Angel Vision Flutter Mobile Client
version: 1.0.0+1

publish_to: 'none'

environment:
  sdk: '>=3.0.0 <4.0.0'

dependencies:
  flutter:
    sdk: flutter
  flutter_riverpod: ^2.4.0
  go_router: ^12.0.0
  dio: ^5.3.0
  camera: ^0.10.5
  hive_flutter: ^1.1.0
  cupertino_icons: ^1.0.5

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^2.0.0

flutter:
  uses-material-design: true
"""
create_file(os.path.join(mobile_root, "pubspec.yaml"), pubspec_yaml)

# lib/main.dart
main_dart = """import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive_flutter/hive_flutter.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Hive.initFlutter();
  
  runApp(
    const ProviderScope(
      child: MyApp(),
    ),
  );
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Angel Vision Mobile',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple, brightness: Brightness.dark),
        useMaterial3: true,
      ),
      home: const Scaffold(
        body: Center(
          child: Text('Angel Vision Mobile Initialized'),
        ),
      ),
    );
  }
}
"""
create_file(os.path.join(mobile_root, "lib", "main.dart"), main_dart)

# Create structural subfolders
subfolders = [
    "lib/core",
    "lib/features/camera",
    "lib/features/authentication",
    "lib/features/returns",
    "lib/features/scanner",
    "lib/features/settings",
    "lib/shared",
    "lib/services",
    "lib/routing"
]

for sf in subfolders:
    dir_path = os.path.join(mobile_root, sf)
    create_file(os.path.join(dir_path, ".gitkeep"), "")

print("Mobile client scaffolding completed successfully.")
