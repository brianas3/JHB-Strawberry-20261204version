import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../api/client.dart';
import '../api/models.dart';
import '../app_services.dart';
import '../replay.dart';
import '../settings.dart';
import '../theme.dart';
import '../widgets/sheets.dart';
import '../widgets/ui.dart';
import 'photo_flow.dart';

/// Home: scan a plant (camera), upload a photo, or try an example.
class ScanTab extends StatefulWidget {
  const ScanTab({super.key, required this.app});

  final AppServices app;

  @override
  State<ScanTab> createState() => _ScanTabState();
}

class _ScanTabState extends State<ScanTab> {
  List<Sample> _samples = const [];

  AppServices get app => widget.app;

  @override
  void initState() {
    super.initState();
    app.settings.addListener(_load);
    _load();
  }

  @override
  void dispose() {
    app.settings.removeListener(_load);
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final samples = await app.settings.client().samples();
      if (mounted) setState(() => _samples = samples);
    } catch (_) {
      // Offline: the scan still tries, and its error says what to do.
    }
  }

  Future<void> _sample(Sample s) async {
    final nav = Navigator.of(context);
    final messenger = ScaffoldMessenger.of(context);
    try {
      final bytes = await app.settings.client().sampleBytes(s);
      openPhoto(nav, app, PhotoInput(bytes: bytes, filename: '${s.slug}.jpg', sample: s));
    } on AdvisorError catch (e) {
      messenger.showSnackBar(SnackBar(content: Text(e.message)));
    } catch (_) {
      messenger.showSnackBar(const SnackBar(content: Text("Can't reach the advisor. Check your connection.")));
    }
  }

  Future<void> _county() async {
    final c = await pickCounty(context, app.settings.county);
    if (c != null) await app.settings.setCounty(c);
  }

  void _allSamples() => showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    builder: (ctx) => SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Examples', style: display(22, width: 112)),
            const SizedBox(height: 4),
            const Text(
              'Real photos from the test set. Some show what happens when the app is not sure.',
              style: TextStyle(fontSize: 14, color: C.muted),
            ),
            const SizedBox(height: 14),
            Flexible(
              child: GridView.count(
                crossAxisCount: 3,
                shrinkWrap: true,
                mainAxisSpacing: 14,
                crossAxisSpacing: 10,
                childAspectRatio: 0.72,
                children: [
                  for (final s in _samples)
                    _SampleCard(
                      sample: s,
                      url: app.settings.client().sampleUrl(s),
                      onTap: () {
                        Navigator.pop(ctx);
                        _sample(s);
                      },
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    ),
  );

  @override
  Widget build(BuildContext context) {
    // The three examples on the home screen: two pests and one photo the app refuses to guess.
    const picks = ['spider-mite', 'corn-earworm', 'unfamiliar'];
    final shown = [...picks.map((p) => _samples.where((s) => s.slug == p).firstOrNull).whereType<Sample>()];
    final examples = shown.length == 3 ? shown : _samples.take(3).toList();
    return Column(
      children: [
        _Header(settings: app.settings, onCounty: _county),
        Expanded(
          child: ListView(
            padding: const EdgeInsets.all(20),
            children: [
              if (replayMode) ...[const _ReplayBanner(), const SizedBox(height: 14)],
              _ScanCard(onTap: () => pickPhoto(context, app, ImageSource.camera)),
              const SizedBox(height: 14),
              OutlinedButton.icon(
                onPressed: () => pickPhoto(context, app, ImageSource.gallery),
                icon: const Icon(Icons.image_outlined, size: 20),
                label: Text(onPhone ? 'Upload from gallery' : 'Upload a photo file'),
              ),
              if (examples.isNotEmpty) ...[
                const SizedBox(height: 24),
                Row(
                  children: [
                    Expanded(child: Text('Try an example', style: display(17, width: 112))),
                    TextButton(onPressed: _allSamples, child: Text('See all ${_samples.length}')),
                  ],
                ),
                const SizedBox(height: 6),
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    for (var i = 0; i < examples.length; i++) ...[
                      if (i > 0) const SizedBox(width: 10),
                      Expanded(
                        child: _SampleCard(
                          sample: examples[i],
                          url: app.settings.client().sampleUrl(examples[i]),
                          onTap: () => _sample(examples[i]),
                        ),
                      ),
                    ],
                  ],
                ),
              ],
              const SizedBox(height: 22),
              const Text(
                'Answers come from UC IPM guidelines, with the source on every step. A photo guess is not a '
                'diagnosis: check in the field and talk to a PCA before spraying.',
                style: TextStyle(fontSize: 13, height: 1.45, color: C.muted),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

/// Replay build only: says this is the offline booth demo with recorded answers.
class _ReplayBanner extends StatelessWidget {
  const _ReplayBanner();

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(14),
    decoration: BoxDecoration(color: C.trapSoft, borderRadius: BorderRadius.circular(14)),
    child: Text(
      'Offline demo: sample photos only. The answers were recorded from the live system'
      '${replayNote.isEmpty ? '' : ' $replayNote'}; photos from the camera or an upload are not checked here.',
      style: const TextStyle(fontSize: 14, height: 1.45, color: C.trapSoftInk, fontWeight: FontWeight.w600),
    ),
  );
}

class _Header extends StatelessWidget {
  const _Header({required this.settings, required this.onCounty});

  final Settings settings;
  final VoidCallback onCounty;

  @override
  Widget build(BuildContext context) {
    return ColoredBox(
      color: C.leaf,
      child: SafeArea(
        bottom: false,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 18, 20, 20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  const _Mark(),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Semantics(
                      header: true,
                      child: Text('Pest Advisor', style: display(19, color: Colors.white)),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              ListenableBuilder(
                listenable: settings,
                builder: (_, _) => OutlinedButton.icon(
                  onPressed: onCounty,
                  style: OutlinedButton.styleFrom(
                    minimumSize: const Size(0, 40),
                    padding: const EdgeInsets.symmetric(horizontal: 14),
                    backgroundColor: Colors.transparent,
                    foregroundColor: Colors.white,
                    side: BorderSide(color: Colors.white.withValues(alpha: 0.28)),
                    shape: const StadiumBorder(),
                    textStyle: const TextStyle(fontFamily: body, fontWeight: FontWeight.w700, fontSize: 14),
                  ),
                  icon: const Icon(Icons.place_outlined, size: 17, color: C.trap),
                  label: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text('${settings.county} County, CA'),
                      const SizedBox(width: 4),
                      const Icon(Icons.expand_more_rounded, size: 18),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// The dark scan card: viewfinder corners and the yellow shutter.
class _ScanCard extends StatelessWidget {
  const _ScanCard({required this.onTap});

  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Material(
    color: C.leafDeep,
    borderRadius: BorderRadius.circular(24),
    clipBehavior: Clip.antiAlias,
    child: InkWell(
      onTap: onTap,
      child: SizedBox(
        height: 268,
        child: CustomPaint(
          painter: _Corners(),
          child: Center(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Semantics(
                  button: true,
                  label: 'Scan a plant with the camera',
                  excludeSemantics: true,
                  child: Container(
                    width: 96,
                    height: 96,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: C.trap,
                      border: Border.all(color: Colors.white, width: 5),
                      boxShadow: [BoxShadow(color: C.trap.withValues(alpha: 0.18), spreadRadius: 8)],
                    ),
                    child: const Icon(Icons.photo_camera_outlined, size: 38, color: C.trapInk),
                  ),
                ),
                const SizedBox(height: 14),
                Text('Scan a plant', style: display(24, color: Colors.white, height: 1.1)),
                const SizedBox(height: 6),
                const Text('Leaf, fruit, flower or the bug itself', style: TextStyle(fontSize: 14, color: C.sage)),
              ],
            ),
          ),
        ),
      ),
    ),
  );
}

class _Corners extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final p = Paint()
      ..color = C.trap
      ..strokeWidth = 3
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;
    const m = 22.0, l = 34.0, r = 10.0;
    for (final (x, y, sx, sy) in [
      (m, m, 1.0, 1.0),
      (size.width - m, m, -1.0, 1.0),
      (m, size.height - m, 1.0, -1.0),
      (size.width - m, size.height - m, -1.0, -1.0),
    ]) {
      canvas.drawPath(
        Path()
          ..moveTo(x, y + sy * l)
          ..lineTo(x, y + sy * r)
          ..quadraticBezierTo(x, y, x + sx * r, y)
          ..lineTo(x + sx * l, y),
        p,
      );
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

/// A small strawberry outline: the app's mark.
class _Mark extends StatelessWidget {
  const _Mark();

  @override
  Widget build(BuildContext context) => const SizedBox(width: 28, height: 28, child: CustomPaint(painter: _Berry()));
}

class _Berry extends CustomPainter {
  const _Berry();

  @override
  void paint(Canvas canvas, Size s) {
    final k = s.width / 28;
    final stroke = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2 * k
      ..strokeCap = StrokeCap.round;
    canvas.drawPath(
      Path()
        ..moveTo(14 * k, 25 * k)
        ..cubicTo(8.5 * k, 25 * k, 5 * k, 20.4 * k, 5 * k, 15.2 * k)
        ..cubicTo(5 * k, 10 * k, 9 * k, 7 * k, 14 * k, 7 * k)
        ..cubicTo(19 * k, 7 * k, 23 * k, 10 * k, 23 * k, 15.2 * k)
        ..cubicTo(23 * k, 20.4 * k, 19.5 * k, 25 * k, 14 * k, 25 * k),
      stroke..color = C.trap,
    );
    canvas.drawPath(
      Path()
        ..moveTo(14 * k, 7 * k)
        ..quadraticBezierTo(14 * k, 3.5 * k, 18 * k, 2.5 * k)
        ..moveTo(14 * k, 7 * k)
        ..quadraticBezierTo(11 * k, 4.5 * k, 8 * k, 5.8 * k),
      stroke..color = Colors.white,
    );
    final dot = Paint()..color = C.trap;
    for (final (x, y) in [(10.5, 12.5), (14.0, 11.5), (17.5, 12.5), (12.0, 16.0), (16.0, 16.0), (14.0, 20.0)]) {
      canvas.drawCircle(Offset(x * k, y * k), 0.9 * k, dot);
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

class _SampleCard extends StatelessWidget {
  const _SampleCard({required this.sample, required this.url, required this.onTap});

  final Sample sample;
  final Uri url;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    label: 'Example: ${sample.caption}',
    excludeSemantics: true,
    child: InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          AspectRatio(
            aspectRatio: 1,
            child: ClipRRect(
              borderRadius: BorderRadius.circular(14),
              child: Image.network(
                url.toString(),
                fit: BoxFit.cover,
                errorBuilder: (_, _, _) => const ColoredBox(color: C.lineSoft),
              ),
            ),
          ),
          const SizedBox(height: 6),
          Text(
            sample.caption,
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700, height: 1.25),
          ),
        ],
      ),
    ),
  );
}
