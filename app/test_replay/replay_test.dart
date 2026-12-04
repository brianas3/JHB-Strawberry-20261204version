// The offline booth demo, compiled as the replay build is: run with
//   flutter test --dart-define=REPLAY=true test_replay
// (scripts/build_replay.sh does). Kept out of test/ because `replayMode` is a compile-time constant.
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:strawberry_advisor/main.dart';
import 'package:strawberry_advisor/replay.dart';
import 'package:strawberry_advisor/screens/photo_flow.dart';
import 'package:strawberry_advisor/screens/result_screen.dart';

import '../test/app_test.dart' as t;

/// The static files of the replay build: demo.json and the recorded answers (replay_data/). Every request is
/// logged, so the tests can show that nothing goes to the API.
MockClient replayFiles(List<http.Request> log) => MockClient((req) async {
  log.add(req);
  final p = req.url.path;
  if (req.method == 'GET' && p == '/demo/demo.json') {
    return http.Response(File('replay_data/demo/demo.json').readAsStringSync(), 200);
  }
  final f = File('replay_data/responses/${p.replaceFirst('/replay/', '')}');
  if (req.method == 'GET' && p.startsWith('/replay/') && f.existsSync()) {
    return http.Response.bytes(f.readAsBytesSync(), 200, headers: {'content-type': 'application/json'});
  }
  return http.Response('', 404);
});

void main() {
  setUpAll(() => expect(replayMode, isTrue, reason: 'run with --dart-define=REPLAY=true'));

  final samples = (jsonDecode(File('replay_data/demo/demo.json').readAsStringSync())['photos'] as List).cast<Map>();

  testWidgets('every sample photo shows its recorded answer, saved to history, with no API call', (tester) async {
    t.phone(tester);
    final log = <http.Request>[];
    final app = await t.services(replayFiles(log));
    for (final s in samples) {
      final sample = (await app.settings.client().samples()).firstWhere((x) => x.slug == s['slug']);
      await tester.pumpWidget(
        t.host(
          ResultScreen(
            key: ValueKey(sample.slug), // a fresh screen (and request) per sample
            app: app,
            input: PhotoInput(bytes: t.pixel, filename: 'x.jpg', sample: sample),
          ),
        ),
      );
      await tester.pumpAndSettle();
      final recorded = jsonDecode(File('replay_data/responses/${s['slug']}.json').readAsStringSync()) as Map;
      expect(app.history.items.first.status, recorded['status'], reason: '${s['slug']}');
      expect(find.text('Offline demo: sample photos only'), findsNothing);
    }
    expect(app.history.items, hasLength(samples.length));
    expect(log.where((r) => r.url.path.contains('app-api') || r.method != 'GET'), isEmpty);
  });

  testWidgets('a photo that is not a sample says so, with nothing to retry and no request', (tester) async {
    t.phone(tester);
    final log = <http.Request>[];
    final app = await t.services(replayFiles(log));
    await tester.pumpWidget(t.host(t.resultFor(app)));
    await tester.pumpAndSettle();
    expect(find.text('Offline demo: sample photos only'), findsOneWidget);
    expect(find.text(replayOnlySamples), findsOneWidget);
    expect(find.text('Try again'), findsNothing);
    expect(log, isEmpty);
    expect(app.history.items, isEmpty);
  });

  testWidgets('home says it is the offline demo', (tester) async {
    t.phone(tester);
    final app = await t.services(replayFiles([]));
    await tester.pumpWidget(t.host(HomeShell(app: app)));
    await tester.pumpAndSettle();
    expect(find.textContaining('Offline demo: sample photos only.'), findsOneWidget);
    expect(find.text('Scan a plant'), findsOneWidget); // same app, same layout
  });
}
