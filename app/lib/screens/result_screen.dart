import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../api/client.dart';
import '../api/models.dart';
import '../app_services.dart';
import '../history.dart';
import '../replay.dart';
import '../theme.dart';
import '../widgets/ladder.dart';
import '../widgets/sheets.dart';
import '../widgets/ui.dart';
import 'photo_flow.dart';

/// The recommendation for one photo: sends it to the advisor (or shows a saved result from History) and picks
/// the screen for the outcome: advice, ask an expert, no pest found, or retake.
class ResultScreen extends StatefulWidget {
  const ResultScreen({super.key, required this.app, this.input, this.saved, this.savedPhoto})
    : assert(input != null || saved != null);

  final AppServices app;
  final PhotoInput? input;

  /// A result reopened from History, with its thumbnail.
  final AnalyzeResult? saved;
  final Uint8List? savedPhoto;

  @override
  State<ResultScreen> createState() => _ResultScreenState();
}

class _ResultScreenState extends State<ResultScreen> {
  AnalyzeResult? _result;
  AdvisorError? _error;

  Uint8List? get _photo => widget.input?.bytes ?? widget.savedPhoto;

  @override
  void initState() {
    super.initState();
    _result = widget.saved;
    if (_result == null) _run();
  }

  Future<void> _run() async {
    setState(() {
      _result = null;
      _error = null;
    });
    final app = widget.app, input = widget.input!;
    try {
      // replayMode is a compile-time constant: the normal build keeps only the API call, unchanged.
      final r = replayMode
          ? await app.settings.client().replayAnswer(input.sample?.slug)
          : await app.settings.client().analyze(input.bytes, filename: input.filename, county: app.settings.county);
      if (!mounted) return;
      setState(() => _result = r);
      _save(r, input.bytes);
    } on AdvisorError catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _save(AnalyzeResult r, Uint8List photo) async {
    final thumb = await widget.app.thumbnail(photo);
    await widget.app.history.add(
      HistoryEntry(
        id: r.requestId.isEmpty ? DateTime.now().microsecondsSinceEpoch.toString() : r.requestId,
        at: DateTime.now(),
        kind: 'photo',
        title: _titleOf(r),
        status: r.raw['status']?.toString() ?? '',
        county: r.county,
        json: r.raw,
        thumb: thumb,
      ),
    );
  }

  /// Back to Scan, then the camera or gallery again (the picker opens straight from this tap).
  void _again(ImageSource source) {
    final nav = Navigator.of(context);
    nav.popUntil((route) => route.isFirst);
    pickPhoto(nav.context, widget.app, source);
  }

  void _share(AnalyzeResult r) => showShare(context, 'Strawberry pest check: ${_titleOf(r)}', shareText(r));

  @override
  Widget build(BuildContext context) {
    final r = _result;
    if (r == null) return _pending();
    return switch (_kind(r)) {
      _Kind.advice => _AdviceView(
        r: r,
        photo: _photo,
        credit: widget.input?.sample?.attribution,
        onShare: () => _share(r),
        onAgain: _again,
      ),
      _Kind.retake => _RetakeView(r: r, photo: _photo, onAgain: _again),
      _Kind.healthy || _Kind.expert => _OutcomeView(
        r: r,
        photo: _photo,
        healthy: _kind(r) == _Kind.healthy,
        onShare: () => _share(r),
        onAgain: _again,
      ),
    };
  }

  Widget _pending() => Scaffold(
    body: ListView(
      padding: EdgeInsets.zero,
      children: [
        PhotoHeader(bytes: _photo, semantic: widget.input?.sample?.caption ?? 'Your photo'),
        Sheet(
          children: _error == null
              ? [
                  const LinearProgressIndicator(minHeight: 3),
                  const SizedBox(height: 18),
                  Text('Checking your photo', style: display(26)),
                  const SizedBox(height: 8),
                  const Text(
                    'First the photo check, then the matching UC IPM guidance. Advice with doses is double-checked '
                    'against its source, so this can take up to a minute.',
                    style: TextStyle(fontSize: 15, height: 1.5, color: C.muted),
                  ),
                ]
              : replayMode && _error!.message == replayOnlySamples
              ? [
                  // Replay build, not a sample photo: nothing to retry.
                  Text('Offline demo: sample photos only', style: display(26)),
                  const SizedBox(height: 8),
                  Text(_error!.message, style: const TextStyle(fontSize: 16, height: 1.5)),
                ]
              : [
                  Text('No result yet', style: display(26)),
                  const SizedBox(height: 8),
                  Text(_error!.message, style: const TextStyle(fontSize: 16, height: 1.5)),
                  const SizedBox(height: 18),
                  FilledButton.icon(
                    onPressed: _run,
                    icon: const Icon(Icons.refresh_rounded),
                    label: const Text('Try again'),
                  ),
                ],
        ),
      ],
    ),
  );
}

enum _Kind { advice, expert, healthy, retake }

_Kind _kind(AnalyzeResult r) => switch (r.status) {
  Status.answered || Status.sourcesOnly => _Kind.advice,
  Status.retakePhoto || Status.photoRequired => _Kind.retake,
  Status.healthy => _Kind.healthy,
  _ => _Kind.expert,
};

/// The headline of a result (also its History title).
String _titleOf(AnalyzeResult r) {
  final name = r.diagnosis?.displayName ?? '';
  return switch (r.status) {
    Status.answered || Status.sourcesOnly => name.isEmpty ? 'Possible pest' : name,
    Status.healthy => 'No pest we cover is visible',
    Status.retakePhoto ||
    Status.photoRequired => r.message.toLowerCase().contains('blur') ? 'Too blurry to check' : 'Take a new photo',
    Status.lowConfidence when r.diagnosis?.unfamiliar == true => "We can't tell what this is",
    Status.lowConfidence => 'Not sure enough to advise',
    Status.unknownLabel => 'Not one of the 21 pests we cover',
    Status.notFound => 'No guidance for this pest yet',
    Status.visionUnavailable || Status.visionNotConnected => 'The photo check is offline',
    Status.other => 'Result',
  };
}

/// The result as plain text for a PCA: what the model guessed, what to check, the steps and their sources.
String shareText(AnalyzeResult r) {
  final a = r.advice, d = r.diagnosis;
  final when = formatDate(r.receivedAt ?? DateTime.now());
  final b = StringBuffer('Strawberry pest check, ${r.county.isEmpty ? '' : '${r.county} County, '}$when\n');
  if (r.status.hasAdvice && d != null) {
    b.writeln('Possible ${d.displayName.toLowerCase()} (${(d.confidence * 100).round()}% photo match).');
    b.writeln('AI photo guess, not confirmed.');
  } else {
    b.writeln('${_titleOf(r)}. ${r.message}');
  }
  if (a.confirmInField.isNotEmpty) b.writeln('\nCheck in the field first: ${_stripRefs(a.confirmInField)}');
  final sources = {for (final s in a.sources) s.id: s};
  var n = 0;
  for (final (cat, name) in lanes) {
    final steps = a.steps.where((s) => s.category == cat).toList();
    if (steps.isEmpty) continue;
    n++;
    b.writeln('\n$n. $name${cat == 'chemical_control' ? ' (last resort)' : ''}');
    for (final s in steps) {
      b.writeln('- ${s.text} [${s.citations.join(', ')}]');
    }
  }
  if (sources.isNotEmpty) {
    b.writeln('\nSources (UC IPM):');
    for (final s in sources.values) {
      b.writeln('${s.id} ${s.title}, ${s.section.replaceAll(' > ', ' › ')}: ${s.url}');
    }
  }
  b.write('\nSent from the Strawberry Pest Advisor (capstone prototype). Please confirm before any treatment.');
  return b.toString();
}

/// "… a hand lens (S5)." → "… a hand lens." (the source is a chip elsewhere).
String _stripRefs(String s) => s.replaceAll(RegExp(r'\s*\((S\d+(,\s*S\d+)*)\)'), '');

/// What the "Regional risk today" row says. [label]: a rated level, or why there is none; [basis]: how a rated
/// level was made; [detail]: the weather service's reason; [long]: the label needs its own line.
typedef RiskLine = ({String label, String basis, String detail, bool long});

RiskLine riskLine(Risk? r) {
  if (r == null) return (label: 'Not connected', basis: '', detail: '', long: false);
  if (r.status == 'unavailable') return (label: 'Unavailable', basis: '', detail: '', long: false);
  if (r.level.isNotEmpty) {
    return (
      label: '${capitalize(r.level)}${r.mock ? ' (test data)' : ''}',
      basis: switch (r.basis) {
        'weather' => 'Weather-based',
        'seasonal' => 'Seasonal (calendar)',
        _ => '',
      },
      detail: r.reason,
      long: false,
    );
  }
  return switch (r.riskStatus) {
    'no_rule' => (label: 'No weather rule for this pest', basis: '', detail: r.why, long: true),
    'no_data' => (label: 'No weather data', basis: '', detail: r.why, long: true),
    // Answered by the service, but in a shape this app does not know yet: no level, so say so.
    _ when r.status == 'ok' => (label: 'Not rated', basis: '', detail: r.why, long: false),
    _ => (label: 'Not connected', basis: '', detail: '', long: false),
  };
}

Widget _riskRow(RiskLine l) => InfoRow(
  icon: Icons.cloud_outlined,
  title: 'Regional risk today',
  trailing: l.long ? null : l.label,
  trailingNote: l.basis.isEmpty ? null : l.basis,
  status: l.long ? l.label : null,
  subtitle: l.detail.isEmpty ? null : l.detail,
);

class _AdviceView extends StatelessWidget {
  const _AdviceView({required this.r, required this.photo, required this.onShare, required this.onAgain, this.credit});

  final AnalyzeResult r;
  final Uint8List? photo;
  final String? credit;
  final VoidCallback onShare;
  final void Function(ImageSource) onAgain;

  @override
  Widget build(BuildContext context) {
    final a = r.advice, d = r.diagnosis;
    final risk = r.risk;
    final products = a.products;
    return Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          PhotoHeader(bytes: photo, label: 'AI photo guess, not confirmed'),
          Sheet(
            children: [
              const Text(
                'Possible pest',
                style: TextStyle(fontSize: 14, fontWeight: FontWeight.w700, color: C.muted),
              ),
              const SizedBox(height: 4),
              Semantics(header: true, child: Text(_titleOf(r), style: display(34, height: 1.02))),
              const SizedBox(height: 10),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  if (d != null && d.confidence > 0) Tag('${(d.confidence * 100).round()}% photo match', bold: true),
                  if (r.county.isNotEmpty) Tag('${r.county} County'),
                  Tag(formatDate(r.receivedAt ?? DateTime.now())),
                ],
              ),
              if (a.confirmInField.isNotEmpty) ...[
                const SizedBox(height: 18),
                FieldCheck(_stripRefs(a.confirmInField)),
              ],
              if (r.expert.recommended || a.expert.recommended) ...[
                const SizedBox(height: 12),
                ExpertRow(
                  title: 'Talk to a PCA before you spray',
                  subtitle: capitalize(r.expert.contact.isEmpty ? a.expert.contact : r.expert.contact),
                  onTap: onShare,
                ),
              ],
              const SizedBox(height: 26),
              const SectionTitle('What to do', subtitle: 'In IPM order: start at the top. Chemicals come last.'),
              const SizedBox(height: 14),
              if (a.steps.isEmpty)
                const Text(
                  'The AI writer is busy right now. The UC IPM sources below have the guidance.',
                  style: TextStyle(fontSize: 15, height: 1.45, color: C.muted),
                )
              else
                IpmLadder(steps: a.steps, sources: a.sources, warnings: a.warnings),
              const SizedBox(height: 20),
              RowGroup(
                rows: [
                  _riskRow(riskLine(risk)),
                  InfoRow(
                    icon: Icons.science_outlined,
                    title: 'JH Biotech products',
                    trailing: products.isNotEmpty
                        ? null
                        : a.productsNote.toLowerCase().contains('pending')
                        ? 'Pending JH review'
                        : 'None listed',
                    subtitle: products.isEmpty
                        ? null
                        : products
                              .map((p) => [p.name, p.detail, p.rate].where((x) => x.isNotEmpty).join(' · '))
                              .join('\n'),
                  ),
                  if (a.sources.isNotEmpty)
                    InfoRow(
                      icon: Icons.description_outlined,
                      title: '${a.sources.length} UC IPM sources',
                      onTap: () => showSourceList(context, a.sources),
                    ),
                ],
              ),
              const SizedBox(height: 14),
              if (a.writer.isNotEmpty)
                Text(
                  'Written by ${a.writer}${a.cached ? ' · saved answer, checked against its sources' : ''}',
                  style: const TextStyle(fontSize: 12, color: C.muted),
                ),
              if (credit != null) ...[
                const SizedBox(height: 4),
                Text('Example photo: $credit', style: const TextStyle(fontSize: 12, color: C.muted)),
              ],
              const SizedBox(height: 20),
            ],
          ),
        ],
      ),
      bottomNavigationBar: BottomActions(
        left: OutlinedButton(onPressed: onShare, child: const Text('Share with PCA')),
        right: FilledButton.icon(
          onPressed: () => onAgain(ImageSource.camera),
          icon: const Icon(Icons.photo_camera_outlined, size: 18),
          label: const Text('New scan'),
        ),
      ),
    );
  }
}

/// No advice from this photo (unfamiliar, unsure, off-list, offline) or no supported pest found.
class _OutcomeView extends StatefulWidget {
  const _OutcomeView({
    required this.r,
    required this.photo,
    required this.healthy,
    required this.onShare,
    required this.onAgain,
  });

  final AnalyzeResult r;
  final Uint8List? photo;
  final bool healthy;
  final VoidCallback onShare;
  final void Function(ImageSource) onAgain;

  @override
  State<_OutcomeView> createState() => _OutcomeViewState();
}

class _OutcomeViewState extends State<_OutcomeView> {
  bool _why = false;

  @override
  Widget build(BuildContext context) {
    final r = widget.r, healthy = widget.healthy;
    final offline = r.status == Status.visionUnavailable || r.status == Status.visionNotConnected;
    final why = healthy
        ? 'Plant health is not verified: the model only knows the 21 strawberry invertebrate pests. If you see '
              'damage, take a close-up of it.'
        : r.expert.reason.isNotEmpty
        ? r.expert.reason
        : 'When the photo check is not sure, the app stops instead of guessing.';
    final contact = capitalize(
      r.expert.contact.isEmpty ? 'a licensed PCA or UC Cooperative Extension' : r.expert.contact,
    );
    return Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          PhotoHeader(bytes: widget.photo, height: 250),
          Sheet(
            children: [
              Row(
                children: [
                  Container(
                    width: 36,
                    height: 36,
                    decoration: BoxDecoration(shape: BoxShape.circle, color: healthy ? C.leaf : C.berry),
                    child: Icon(
                      healthy ? Icons.check_rounded : Icons.priority_high_rounded,
                      color: Colors.white,
                      size: 20,
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      healthy
                          ? 'No supported pest found'
                          : offline
                          ? 'Try again in a few minutes'
                          : 'No advice from this photo',
                      style: TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.w700,
                        color: healthy ? C.leaf : C.berryText,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Semantics(header: true, child: Text(_titleOf(r), style: display(30))),
              const SizedBox(height: 10),
              Text(r.message, style: const TextStyle(fontSize: 16, height: 1.5)),
              const SizedBox(height: 18),
              RowGroup(
                rows: [
                  const InfoRow(
                    icon: Icons.center_focus_strong_outlined,
                    title: 'Take a close-up',
                    subtitle: 'Fill the frame with the insect or the damaged leaf or fruit.',
                  ),
                  InfoRow(
                    icon: Icons.person_outline_rounded,
                    title: 'Ask an expert',
                    subtitle: contact,
                    accent: C.berry,
                    titleColor: C.berryText,
                    onTap: widget.onShare,
                  ),
                ],
              ),
              const SizedBox(height: 6),
              TextButton.icon(
                style: TextButton.styleFrom(alignment: Alignment.centerLeft, minimumSize: const Size(0, 44)),
                onPressed: () => setState(() => _why = !_why),
                icon: Icon(_why ? Icons.expand_less_rounded : Icons.expand_more_rounded),
                label: Text(healthy ? 'What does this mean?' : 'Why no answer?'),
              ),
              if (_why) Text(why, style: const TextStyle(fontSize: 14, height: 1.45, color: C.muted)),
              const SizedBox(height: 24),
            ],
          ),
        ],
      ),
      bottomNavigationBar: BottomActions(
        left: OutlinedButton(
          onPressed: () => widget.onAgain(ImageSource.gallery),
          child: Text(onPhone ? 'From gallery' : 'From file'),
        ),
        right: FilledButton.icon(
          onPressed: () => widget.onAgain(ImageSource.camera),
          icon: const Icon(Icons.photo_camera_outlined, size: 18),
          label: const Text('New photo'),
        ),
      ),
    );
  }
}

/// The photo check sent the photo back (blurry or unreadable).
class _RetakeView extends StatelessWidget {
  const _RetakeView({required this.r, required this.photo, required this.onAgain});

  final AnalyzeResult r;
  final Uint8List? photo;
  final void Function(ImageSource) onAgain;

  @override
  Widget build(BuildContext context) {
    Widget tip(IconData icon, String text) => Padding(
      padding: const EdgeInsets.only(top: 12),
      child: Row(
        children: [
          Icon(icon, color: C.trap, size: 22),
          const SizedBox(width: 12),
          Expanded(
            child: Text(text, style: const TextStyle(fontSize: 15, color: Colors.white)),
          ),
        ],
      ),
    );
    return Scaffold(
      backgroundColor: C.leafDeep,
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            SizedBox(
              height: 310,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  ClipRRect(
                    borderRadius: BorderRadius.circular(22),
                    child: photo == null
                        ? const ColoredBox(color: Colors.black26)
                        : Image.memory(photo!, fit: BoxFit.cover, semanticLabel: 'Your photo'),
                  ),
                  const Padding(
                    padding: EdgeInsets.all(18),
                    child: CustomPaint(painter: _DashedFrame()),
                  ),
                  const Positioned(top: 0, left: 0, child: BackCircle()),
                ],
              ),
            ),
            const SizedBox(height: 22),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 8),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Tag('Photo check', bold: true, bg: C.trap, fg: C.trapInk, border: null),
                  const SizedBox(height: 14),
                  Semantics(
                    header: true,
                    child: Text(_titleOf(r), style: display(30, color: Colors.white)),
                  ),
                  const SizedBox(height: 10),
                  Text(r.message, style: const TextStyle(fontSize: 16, height: 1.5, color: Color(0xFFD4E0D8))),
                  const SizedBox(height: 4),
                  tip(Icons.wb_sunny_outlined, 'Daylight, no flash glare'),
                  tip(Icons.center_focus_strong_outlined, 'One leaf, fruit or bug fills the frame'),
                  tip(Icons.back_hand_outlined, 'Tap to focus, then hold still'),
                ],
              ),
            ),
          ],
        ),
      ),
      bottomNavigationBar: SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 8, 20, 16),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              FilledButton.icon(
                style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(58)),
                onPressed: () => onAgain(ImageSource.camera),
                icon: const Icon(Icons.photo_camera_outlined),
                label: const Text('Retake photo'),
              ),
              TextButton(
                onPressed: () => onAgain(ImageSource.gallery),
                child: Text(
                  onPhone ? 'Choose from gallery instead' : 'Choose a photo file instead',
                  style: const TextStyle(color: Colors.white),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _DashedFrame extends CustomPainter {
  const _DashedFrame();

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = C.trap
      ..strokeWidth = 3
      ..style = PaintingStyle.stroke;
    final path = Path()..addRRect(RRect.fromRectAndRadius(Offset.zero & size, const Radius.circular(14)));
    for (final m in path.computeMetrics()) {
      for (var d = 0.0; d < m.length; d += 14) {
        canvas.drawPath(m.extractPath(d, d + 8), paint);
      }
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
