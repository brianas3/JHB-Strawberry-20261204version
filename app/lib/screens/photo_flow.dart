import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../api/models.dart';
import '../app_services.dart';
import '../camera/web_camera.dart';
import '../widgets/ui.dart';
import 'camera_screen.dart';
import 'result_screen.dart';

/// A photo to analyze, from the camera, the gallery or an example.
class PhotoInput {
  const PhotoInput({required this.bytes, required this.filename, this.sample});

  final Uint8List bytes;
  final String filename;
  final Sample? sample;
}

final _picker = ImagePicker();

/// Take or choose a photo, then open its result. Starts the picker before any await: browsers only open a file
/// or camera picker straight from the tap.
Future<void> pickPhoto(BuildContext context, AppServices app, ImageSource source) async {
  final nav = Navigator.of(context);
  final messenger = ScaffoldMessenger.of(context);
  // A laptop browser would only open a file picker for the camera button, so it gets the in-page webcam.
  if (source == ImageSource.camera && kIsWeb && !onPhone && WebCamera.supported) {
    final jpeg = await nav.push<Uint8List>(MaterialPageRoute(builder: (_) => const CameraScreen()));
    if (jpeg != null) openPhoto(nav, app, PhotoInput(bytes: jpeg, filename: 'webcam.jpg'));
    return;
  }
  final XFile? f;
  try {
    // The model reads 1024 px photos; 2048 px keeps that detail and keeps uploads small on field networks.
    f = await _picker.pickImage(source: source, maxWidth: 2048, maxHeight: 2048, imageQuality: 90);
  } catch (_) {
    messenger.showSnackBar(
      SnackBar(
        content: Text(
          source == ImageSource.camera
              ? 'The camera could not be opened. Upload a photo instead.'
              : 'The photo could not be opened.',
        ),
      ),
    );
    return;
  }
  if (f == null) return;
  final bytes = await f.readAsBytes();
  openPhoto(nav, app, PhotoInput(bytes: bytes, filename: f.name.isEmpty ? 'photo.jpg' : f.name));
}

void openPhoto(NavigatorState nav, AppServices app, PhotoInput input) {
  nav.push(
    MaterialPageRoute(
      builder: (_) => ResultScreen(app: app, input: input),
    ),
  );
}
