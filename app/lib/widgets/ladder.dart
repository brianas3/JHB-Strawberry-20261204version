import 'package:flutter/material.dart';

import '../api/models.dart';
import '../theme.dart';
import 'sheets.dart';

/// IPM order: identify and monitor first, chemical last. The ladder numbers the categories present in this order.
const lanes = [
  ('identification', 'Identify'),
  ('damage', 'Damage'),
  ('life_cycle', 'Life cycle'),
  ('monitoring', 'Monitor'),
  ('cultural_control', 'Cultural control'),
  ('biological_control', 'Biological control'),
  ('organic_control', 'Organic options'),
  ('chemical_control', 'Chemical control'),
  ('management', 'Management'),
  ('overview', 'Overview'),
];

/// The signature of the app: what to do as a ladder in IPM order, every step with its UC IPM sources.
/// Chemical control is the last rung, marked "Last resort".
class IpmLadder extends StatelessWidget {
  const IpmLadder({super.key, required this.steps, required this.sources, this.warnings = const []});

  final List<AdviceStep> steps;
  final List<Source> sources;

  /// Shown under the chemical rung (UC IPM table dates, label reminders), or at the end without one.
  final List<String> warnings;

  @override
  Widget build(BuildContext context) {
    final rungs = [
      for (final (cat, name) in lanes)
        if (steps.any((s) => s.category == cat)) (cat, name, steps.where((s) => s.category == cat).toList()),
    ];
    final hasChemical = rungs.any((r) => r.$1 == 'chemical_control');
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Stack(
          children: [
            // The rail behind the markers.
            Positioned(left: 15, top: 16, bottom: 30, child: Container(width: 2, color: C.sage)),
            Column(
              children: [
                for (var i = 0; i < rungs.length; i++)
                  Padding(
                    padding: EdgeInsets.only(bottom: i == rungs.length - 1 ? 0 : 18),
                    child: _Rung(
                      n: i + 1,
                      title: rungs[i].$2,
                      steps: rungs[i].$3,
                      sources: sources,
                      lastResort: rungs[i].$1 == 'chemical_control',
                      notes: rungs[i].$1 == 'chemical_control' ? warnings : const [],
                    ),
                  ),
              ],
            ),
          ],
        ),
        if (!hasChemical)
          for (final w in warnings)
            Padding(
              padding: const EdgeInsets.only(top: 10),
              child: Text(w, style: const TextStyle(fontSize: 12, height: 1.4, color: C.muted)),
            ),
      ],
    );
  }
}

class _Rung extends StatelessWidget {
  const _Rung({
    required this.n,
    required this.title,
    required this.steps,
    required this.sources,
    required this.lastResort,
    required this.notes,
  });

  final int n;
  final String title;
  final List<AdviceStep> steps;
  final List<Source> sources;
  final bool lastResort;
  final List<String> notes;

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          width: 32,
          height: 32,
          alignment: Alignment.center,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            color: lastResort ? C.card : C.leaf,
            border: lastResort ? Border.all(color: C.berry, width: 2) : null,
          ),
          child: Text('$n', style: display(15, width: 100, color: lastResort ? C.berryText : Colors.white)),
        ),
        const SizedBox(width: 14),
        Expanded(
          child: Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: C.card,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: C.line),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Expanded(
                      child: Semantics(
                        header: true,
                        child: Text(title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
                      ),
                    ),
                    if (lastResort)
                      const Text(
                        'Last resort',
                        style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: C.berryText),
                      ),
                  ],
                ),
                for (final s in steps) ...[
                  const SizedBox(height: 6),
                  Text(s.text, style: const TextStyle(fontSize: 15, height: 1.45)),
                  const SizedBox(height: 10),
                  Wrap(
                    spacing: 6,
                    runSpacing: 6,
                    crossAxisAlignment: WrapCrossAlignment.center,
                    children: [
                      for (final id in s.citations)
                        SourceChip(
                          id: id,
                          onTap: () {
                            final src = sources.where((x) => x.id == id).firstOrNull;
                            if (src != null) showSource(context, src, usedIn: 'step $n');
                          },
                        ),
                      if (s.partial) PartialBadge(onTap: () => showPartial(context, s.supportNote)),
                    ],
                  ),
                ],
                for (final w in notes) ...[
                  const SizedBox(height: 10),
                  Text(w, style: const TextStyle(fontSize: 12, height: 1.4, color: C.muted)),
                ],
              ],
            ),
          ),
        ),
      ],
    );
  }
}

/// A citation: opens the UC IPM source.
class SourceChip extends StatelessWidget {
  const SourceChip({super.key, required this.id, required this.onTap});

  final String id;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    label: 'Show source $id',
    excludeSemantics: true,
    child: Material(
      color: C.ground,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(8),
        side: const BorderSide(color: C.sage),
      ),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(8),
        // Sized to its label: an aligned Container would stretch across the Wrap.
        child: SizedBox(
          height: 32,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: Center(
              widthFactor: 1,
              child: Text(
                id,
                style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: C.leaf),
              ),
            ),
          ),
        ),
      ),
    ),
  );
}

/// The claim check found this step only partly in its source; tap for what is missing.
class PartialBadge extends StatelessWidget {
  const PartialBadge({super.key, required this.onTap});

  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Material(
    color: C.trapSoft,
    borderRadius: BorderRadius.circular(8),
    child: InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(8),
      child: const Padding(
        padding: EdgeInsets.symmetric(horizontal: 8, vertical: 7),
        child: Text(
          'Partly in source',
          style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: C.trapSoftInk),
        ),
      ),
    ),
  );
}
