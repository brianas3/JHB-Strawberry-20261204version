import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';

import '../api/models.dart';
import '../settings.dart';
import '../theme.dart';
import 'ui.dart';

Future<T?> _sheet<T>(BuildContext context, Widget Function(BuildContext) child) => showModalBottomSheet<T>(
  context: context,
  isScrollControlled: true,
  shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(28))),
  builder: (ctx) => SafeArea(
    child: Padding(
      padding: EdgeInsets.fromLTRB(20, 0, 20, 20 + MediaQuery.viewInsetsOf(ctx).bottom),
      child: child(ctx),
    ),
  ),
);

/// Pick a quick county or type another one. Returns null when dismissed.
Future<String?> pickCounty(BuildContext context, String current) {
  final typed = TextEditingController();
  return _sheet<String>(
    context,
    (ctx) => Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('Your county', style: display(22, width: 112)),
        const SizedBox(height: 4),
        const Text('Used for the regional pest risk.', style: TextStyle(color: C.muted, fontSize: 14)),
        const SizedBox(height: 16),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final c in counties)
              ChoiceChip(
                label: Text(c),
                selected: c == current,
                showCheckmark: false,
                selectedColor: C.trap,
                backgroundColor: C.card,
                side: BorderSide(color: c == current ? C.trap : C.line),
                labelStyle: TextStyle(fontWeight: FontWeight.w700, color: c == current ? C.trapInk : C.ink),
                onSelected: (_) => Navigator.pop(ctx, c),
              ),
          ],
        ),
        const SizedBox(height: 16),
        TextField(
          controller: typed,
          textCapitalization: TextCapitalization.words,
          decoration: const InputDecoration(labelText: 'Other county'),
          onSubmitted: (v) => Navigator.pop(ctx, v.trim().isEmpty ? null : v.trim()),
        ),
      ],
    ),
  );
}

/// One UC IPM source, with a link to the page.
Future<void> showSource(BuildContext context, Source s, {String usedIn = ''}) => _sheet<void>(
  context,
  (ctx) => Column(
    mainAxisSize: MainAxisSize.min,
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Align(
        alignment: Alignment.centerLeft,
        child: Tag(
          'Source ${s.id}${usedIn.isEmpty ? '' : ' · used in $usedIn'}',
          bold: true,
          bg: C.chip,
          fg: C.leaf,
          border: null,
        ),
      ),
      const SizedBox(height: 12),
      Text(s.title, style: display(24, width: 112, height: 1.1)),
      if (s.section.isNotEmpty) ...[
        const SizedBox(height: 4),
        Text(s.section.replaceAll(' > ', ' › '), style: const TextStyle(fontSize: 14, color: C.muted)),
      ],
      Text(
        'UC IPM${s.updated.isEmpty ? '' : ' · updated ${s.updated}'}',
        style: const TextStyle(fontSize: 14, color: C.muted),
      ),
      if (s.excerpt.isNotEmpty) ...[
        const SizedBox(height: 14),
        Flexible(
          child: SingleChildScrollView(
            child: Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(color: C.ground, borderRadius: BorderRadius.circular(16)),
              child: Text('${s.excerpt}…', style: const TextStyle(fontSize: 15, height: 1.5)),
            ),
          ),
        ),
      ],
      const SizedBox(height: 14),
      if (s.url.isNotEmpty)
        FilledButton.icon(
          style: FilledButton.styleFrom(backgroundColor: C.leaf, foregroundColor: Colors.white),
          onPressed: () => launchUrl(Uri.parse(s.url), mode: LaunchMode.externalApplication),
          icon: const Icon(Icons.open_in_new_rounded, size: 18),
          label: const Text('Open on UC IPM'),
          iconAlignment: IconAlignment.end,
        ),
      const SizedBox(height: 8),
      const Text('Text © UC Regents, quoted for educational use.', style: TextStyle(fontSize: 12, color: C.muted)),
    ],
  ),
);

/// All sources of an answer; tap one to open it.
Future<void> showSourceList(BuildContext context, List<Source> sources) => _sheet<void>(
  context,
  (ctx) => Column(
    mainAxisSize: MainAxisSize.min,
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Text('${sources.length} UC IPM sources', style: display(22, width: 112)),
      const SizedBox(height: 12),
      Flexible(
        child: SingleChildScrollView(
          child: RowGroup(
            rows: [
              for (final s in sources)
                InfoRow(
                  icon: Icons.description_outlined,
                  title: '${s.id}  ${s.title}',
                  subtitle: s.section.replaceAll(' > ', ' › '),
                  onTap: () => showSource(ctx, s),
                ),
            ],
          ),
        ),
      ),
    ],
  ),
);

/// Send a result to a PCA: copy the text, or open email or WhatsApp with it.
Future<void> showShare(BuildContext context, String subject, String text) => _sheet<void>(
  context,
  (ctx) => Column(
    mainAxisSize: MainAxisSize.min,
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Text('Share with a PCA', style: display(22, width: 112)),
      const SizedBox(height: 4),
      const Text(
        'Sends the result and its UC IPM sources as text. Attach the photo yourself if needed.',
        style: TextStyle(fontSize: 14, color: C.muted),
      ),
      const SizedBox(height: 14),
      RowGroup(
        rows: [
          InfoRow(
            icon: Icons.copy_rounded,
            title: 'Copy text',
            onTap: () async {
              await Clipboard.setData(ClipboardData(text: text));
              if (!ctx.mounted) return;
              Navigator.pop(ctx);
              ScaffoldMessenger.of(context)
                  .showSnackBar(const SnackBar(content: Text('Copied. Paste it in a message.')));
            },
          ),
          InfoRow(
            icon: Icons.mail_outline_rounded,
            title: 'Email',
            onTap: () => launchUrl(emailShareUri(subject, text)),
          ),
          InfoRow(
            icon: Icons.chat_outlined,
            title: 'WhatsApp',
            onTap: () => launchUrl(whatsAppShareUri(text), mode: LaunchMode.externalApplication),
          ),
        ],
      ),
    ],
  ),
);

/// mailto: with the subject and body percent-encoded (RFC 6068: spaces as %20, never "+").
Uri emailShareUri(String subject, String text) =>
    Uri.parse('mailto:?subject=${Uri.encodeComponent(subject)}&body=${Uri.encodeComponent(text)}');

/// WhatsApp's click-to-chat link: the text is prefilled, the grower picks the contact.
Uri whatsAppShareUri(String text) => Uri.parse('https://wa.me/?text=${Uri.encodeComponent(text)}');

/// What a "partly in source" step is missing.
Future<void> showPartial(BuildContext context, String note) => _sheet<void>(
  context,
  (ctx) => Column(
    mainAxisSize: MainAxisSize.min,
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Text('Partly in the source', style: display(22, width: 112)),
      const SizedBox(height: 8),
      const Text(
        'A second check found that the cited UC IPM text supports the main point of this step, not every detail.',
        style: TextStyle(fontSize: 15, height: 1.45),
      ),
      if (note.isNotEmpty) ...[
        const SizedBox(height: 12),
        Container(
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(color: C.trapSoft, borderRadius: BorderRadius.circular(14)),
          child: Text(note, style: const TextStyle(fontSize: 14, height: 1.45, color: C.trapSoftInk)),
        ),
      ],
    ],
  ),
);
