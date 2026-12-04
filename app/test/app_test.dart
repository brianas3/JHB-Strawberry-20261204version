// Offline tests: contract examples parse, the client speaks the API, history persists, every screen renders
// its outcome (the app is photo-only: no questions, no settings), the regional risk row says what the weather
// service answered, and the share links carry the exact text. Fixtures are the RAG block's recorded contract
// examples (the meeting point of client and API) and the weather service's recorded /risk answers
// (test/fixtures/risk); the few hand-written responses below are marked as such.
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:strawberry_advisor/api/client.dart';
import 'package:strawberry_advisor/api/models.dart';
import 'package:strawberry_advisor/app_services.dart';
import 'package:strawberry_advisor/history.dart';
import 'package:strawberry_advisor/main.dart';
import 'package:strawberry_advisor/screens/photo_flow.dart';
import 'package:strawberry_advisor/screens/result_screen.dart';
import 'package:strawberry_advisor/settings.dart';
import 'package:strawberry_advisor/theme.dart';
import 'package:strawberry_advisor/widgets/sheets.dart';
import 'package:strawberry_advisor/widgets/ui.dart';

const examples = '../strawberry-rag/contracts/examples';
String example(String name) => File('$examples/$name').readAsStringSync();
final answered = example('analyze_spider_mite_answered.json');
final lowConfidence = example('analyze_low_confidence.json');

/// The answered example with its `risk` replaced (null: the key removed, as from an older API).
String answeredWithRisk(Map<String, dynamic>? risk) {
  final j = jsonDecode(answered) as Map<String, dynamic>;
  risk == null ? j.remove('risk') : j['risk'] = risk;
  return jsonEncode(j);
}

/// A weather-service response recorded from GET 127.0.0.1:8050/risk?county=Ventura&pest_group=… (2026-11-10),
/// wrapped as the RAG API passes it on (`{"status": "ok", ...}`, strawberry-rag/kb/integration.py).
Map<String, dynamic> recordedRisk(String pestGroup) => {
  'status': 'ok',
  ...jsonDecode(File('test/fixtures/risk/ventura_$pestGroup.json').readAsStringSync()) as Map<String, dynamic>,
};

/// Hand-written responses in the contract's shape (no recorded example exists for these statuses).
const retake =
    '{"request_id": "r1", "received_at": "2026-10-25T10:00:00+00:00", "county": "Ventura", '
    '"status": "retake_photo", "message": "The photo looks blurry. Please take a new photo in good light, holding '
    'the camera steady.", "talk_to_expert": {"recommended": false, "reason": "", "contact": ""}}';
const healthy =
    '{"request_id": "h1", "received_at": "2026-10-25T10:00:00+00:00", "county": "Ventura", '
    '"status": "healthy", "message": "No supported pest was recognised.", '
    '"talk_to_expert": {"recommended": false, "reason": "", "contact": ""}}';

/// A fake API: /demo/demo.json and /app-api/analyze.
MockClient fakeApi({String analyze = '{}', int status = 200, void Function(http.Request)? seen}) =>
    MockClient((req) async {
      seen?.call(req);
      const json = {'content-type': 'application/json'};
      return switch (req.url.path) {
        '/demo/demo.json' => http.Response('{"photos": []}', 200),
        '/app-api/analyze' => http.Response(analyze, status, headers: json),
        _ => http.Response('', 404),
      };
    });

Future<AppServices> services(http.Client c, {Map<String, Object> prefs = const {}}) async {
  SharedPreferences.setMockInitialValues(prefs);
  final s = await Settings.load(inner: c);
  return AppServices(settings: s, history: HistoryStore(s.prefs), thumbnail: (_) async => null);
}

Widget host(Widget child) => MaterialApp(
  theme: buildTheme(),
  builder: (context, c) => PhoneFrame(child: c!),
  home: child,
);

/// A tall phone, so long results are laid out without scrolling in most checks.
void phone(WidgetTester tester) {
  tester.view.physicalSize = const Size(1170, 2532);
  tester.view.devicePixelRatio = 3;
  addTearDown(tester.view.reset);
}

/// A 1×1 PNG, enough for Image.memory.
final pixel = Uint8List.fromList(
  base64Decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII='),
);

Widget resultFor(AppServices app) => ResultScreen(
  app: app,
  input: PhotoInput(bytes: pixel, filename: 'p.png'),
);

void main() {
  group('contract examples', () {
    test('answered example parses into steps, sources and expert', () {
      final r = AnalyzeResult(jsonDecode(answered));
      expect(r.status, Status.answered);
      expect(r.diagnosis!.displayName, 'Spider mites');
      expect(r.advice.steps, isNotEmpty);
      expect(r.advice.steps.every((s) => s.citations.isNotEmpty), isTrue);
      expect(r.advice.sources.map((s) => s.id), containsAll(r.advice.steps.expand((s) => s.citations)));
      expect(r.advice.steps.where((s) => s.partial), isNotEmpty);
    });

    test('low-confidence example asks for an expert', () {
      final r = AnalyzeResult(jsonDecode(lowConfidence));
      expect(r.status, Status.lowConfidence);
      expect(r.status.hasAdvice, isFalse);
      expect(r.expert.recommended, isTrue);
    });

    test('unknown status and missing fields do not crash', () {
      final r = AnalyzeResult({'status': 'something_new', 'message': 'x'});
      expect(r.status, Status.other);
      expect(r.advice.steps, isEmpty);
      expect(r.diagnosis, isNull);
    });

    test('share text carries the guess, the steps in IPM order and the sources', () {
      final text = shareText(AnalyzeResult(jsonDecode(answered)));
      expect(text, contains('Possible spider mites'));
      expect(text, contains('not confirmed'));
      expect(text.indexOf('Identify'), lessThan(text.indexOf('Chemical control (last resort)')));
      expect(text, contains('https://'));
    });
  });

  group('client', () {
    test('analyze sends the photo and county as multipart to the keyless endpoint', () async {
      late http.Request sent;
      final c = AdvisorClient(
        base: Uri.parse('http://x/'),
        inner: fakeApi(analyze: answered, seen: (r) => sent = r),
      );
      final r = await c.analyze(pixel, filename: 'p.png', county: 'Ventura');
      expect(r.status, Status.answered);
      expect(sent.url.path, '/app-api/analyze');
      expect(sent.headers.containsKey('X-API-Key'), isFalse);
      final body = latin1.decode(sent.bodyBytes);
      expect(body, contains('name="county"\r\n\r\nVentura'));
      expect(body, contains('name="photo"; filename="p.png"'));
    });

    test('error statuses become messages the grower can act on', () async {
      for (final (status, text) in [(401, 'closed'), (413, '10 MB'), (429, 'Wait a moment')]) {
        final c = AdvisorClient(
          base: Uri.parse('http://x/'),
          inner: fakeApi(analyze: '{}', status: status),
        );
        expect(
          () => c.analyze(pixel, filename: 'p.png'),
          throwsA(isA<AdvisorError>().having((e) => e.message, 'message', contains(text))),
        );
      }
    });
  });

  group('history', () {
    HistoryEntry entry(int i) =>
        HistoryEntry(id: '$i', at: DateTime(2026, 10, 25), kind: 'photo', title: 'T$i', status: 'answered', json: {});

    test('keeps the newest first, at most the limit, and survives a reload', () async {
      SharedPreferences.setMockInitialValues({});
      final prefs = await SharedPreferences.getInstance();
      final h = HistoryStore(prefs, limit: 3);
      for (var i = 0; i < 5; i++) {
        await h.add(entry(i));
      }
      expect(h.items.map((e) => e.id), ['4', '3', '2']);
      expect(HistoryStore(prefs, limit: 3).items.map((e) => e.id), ['4', '3', '2']);
      await h.clear();
      expect(HistoryStore(prefs).items, isEmpty);
    });

    test('entries from the removed Ask tab are dropped on load', () async {
      final q = entry(1).toJson()..['kind'] = 'question';
      SharedPreferences.setMockInitialValues({
        'history': jsonEncode([q, entry(2).toJson()]),
      });
      expect(HistoryStore(await SharedPreferences.getInstance()).items.map((e) => e.id), ['2']);
    });

    test('unreadable storage starts empty', () async {
      SharedPreferences.setMockInitialValues({'history': 'not json'});
      expect(HistoryStore(await SharedPreferences.getInstance()).items, isEmpty);
    });
  });

  group('screens', () {
    testWidgets('home: scan, upload, county, two tabs, and nothing for administrators', (tester) async {
      phone(tester);
      final app = await services(fakeApi());
      await tester.pumpWidget(host(HomeShell(app: app)));
      await tester.pumpAndSettle();
      expect(find.text('Scan a plant'), findsOneWidget);
      expect(find.text('Upload from gallery'), findsOneWidget); // tests run as Android
      expect(find.text('Ventura County, CA'), findsOneWidget);
      for (final t in ['Scan', 'History']) {
        expect(find.text(t), findsOneWidget);
      }
      expect(find.text('Ask'), findsNothing);
      expect(find.byTooltip('Settings'), findsNothing);
    });

    testWidgets('on a laptop screen the app stays one phone-width column', (tester) async {
      tester.view.physicalSize = const Size(1366, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      final app = await services(fakeApi());
      await tester.pumpWidget(host(HomeShell(app: app)));
      await tester.pumpAndSettle();
      final upload = tester.getRect(find.widgetWithText(OutlinedButton, 'Upload from gallery'));
      expect(upload.width, lessThanOrEqualTo(PhoneFrame.width));
      expect(upload.center.dx, closeTo(683, 1)); // centred
    });

    testWidgets('pest found: the IPM ladder, sources, and the scan is saved to history', (tester) async {
      phone(tester);
      final app = await services(fakeApi(analyze: answered));
      await tester.pumpWidget(host(resultFor(app)));
      await tester.pumpAndSettle();
      expect(find.text('Spider mites'), findsOneWidget);
      expect(find.text('AI photo guess, not confirmed'), findsOneWidget);
      expect(find.text('Check in the field first'), findsOneWidget);
      expect(find.text('Talk to a PCA before you spray'), findsOneWidget);
      expect(find.text('What to do'), findsOneWidget);
      for (final rung in ['Identify', 'Monitor', 'Biological control', 'Chemical control']) {
        expect(find.text(rung), findsOneWidget);
      }
      expect(find.text('Last resort'), findsOneWidget);
      expect(find.text('Partly in source'), findsWidgets);
      expect(find.text('Share with PCA'), findsOneWidget);
      expect(app.history.items.single.title, 'Spider mites');

      final chip = find.text('S5');
      await tester.ensureVisible(chip);
      await tester.pumpAndSettle();
      await tester.tap(chip);
      await tester.pumpAndSettle();
      expect(find.text('Source S5 · used in step 2'), findsOneWidget);
      expect(find.text('Open on UC IPM'), findsOneWidget);
    });

    testWidgets('not sure: ask an expert, no advice', (tester) async {
      phone(tester);
      final app = await services(fakeApi(analyze: lowConfidence));
      await tester.pumpWidget(host(resultFor(app)));
      await tester.pumpAndSettle();
      expect(find.text('Not sure enough to advise'), findsOneWidget);
      expect(find.text('No advice from this photo'), findsOneWidget);
      expect(find.text('Ask an expert'), findsOneWidget);
      expect(find.text('What to do'), findsNothing);
      await tester.ensureVisible(find.text('Why no answer?'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Why no answer?'));
      await tester.pumpAndSettle();
      expect(find.textContaining('below'), findsOneWidget); // the server's reason: "Photo confidence 41% is below 73%."
    });

    testWidgets('blurry photo: retake screen', (tester) async {
      phone(tester);
      final app = await services(fakeApi(analyze: retake));
      await tester.pumpWidget(host(resultFor(app)));
      await tester.pumpAndSettle();
      expect(find.text('Too blurry to check'), findsOneWidget);
      expect(find.text('Retake photo'), findsOneWidget);
    });

    testWidgets('no supported pest: healthy screen without claiming health', (tester) async {
      phone(tester);
      final app = await services(fakeApi(analyze: healthy));
      await tester.pumpWidget(host(resultFor(app)));
      await tester.pumpAndSettle();
      expect(find.text('No pest we cover is visible'), findsOneWidget);
      expect(find.text('No supported pest found'), findsOneWidget);
    });

    testWidgets('history: empty state, then a saved scan reopens without the network', (tester) async {
      phone(tester);
      final app = await services(fakeApi());
      await tester.pumpWidget(host(HomeShell(app: app)));
      await tester.pumpAndSettle();
      await tester.tap(find.text('History'));
      await tester.pumpAndSettle();
      expect(find.text('No scans yet'), findsOneWidget);

      await app.history.add(
        HistoryEntry(
          id: 'x',
          at: DateTime(2026, 10, 25),
          kind: 'photo',
          title: 'Spider mites',
          status: 'answered',
          county: 'Ventura',
          json: jsonDecode(answered) as Map<String, dynamic>,
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Oct 25, 2026 · Ventura'), findsOneWidget);
      await tester.tap(find.text('Spider mites'));
      await tester.pumpAndSettle();
      expect(find.text('What to do'), findsOneWidget);

      await tester.pageBack();
      await tester.pumpAndSettle();
      await tester.tap(find.text('Clear'));
      await tester.pumpAndSettle();
      await tester.tap(find.widgetWithText(TextButton, 'Clear').last);
      await tester.pumpAndSettle();
      expect(find.text('No scans yet'), findsOneWidget);
    });

    testWidgets('share sheet: copy puts the full share text on the clipboard', (tester) async {
      phone(tester);
      String? copied;
      final messenger = tester.binding.defaultBinaryMessenger;
      messenger.setMockMethodCallHandler(SystemChannels.platform, (call) async {
        if (call.method == 'Clipboard.setData') copied = (call.arguments as Map)['text'] as String?;
        return null;
      });
      addTearDown(() => messenger.setMockMethodCallHandler(SystemChannels.platform, null));
      final app = await services(fakeApi(analyze: answered));
      await tester.pumpWidget(host(resultFor(app)));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Share with PCA'));
      await tester.pumpAndSettle();
      for (final t in ['Copy text', 'Email', 'WhatsApp']) {
        expect(find.text(t), findsOneWidget);
      }
      await tester.tap(find.text('Copy text'));
      await tester.pumpAndSettle();
      expect(copied, shareText(AnalyzeResult(jsonDecode(answered))));
      expect(find.text('Copied. Paste it in a message.'), findsOneWidget);
    });
  });

  group('regional risk row', () {
    // (case, the API's `risk`, texts the row shows, texts it must not show). The recorded fixtures are rated
    // "low" (spider mites: weather; armyworms: seasonal) and "no_rule" (loopers).
    final spider = recordedRisk('spider_mites'), army = recordedRisk('armyworms'), loopers = recordedRisk('loopers');
    final cases = <(String, Map<String, dynamic>?, List<String>, List<String>)>[
      (
        'rated, weather-based (spider mites, recorded)',
        spider,
        ['Low', 'Weather-based', spider['reason'] as String],
        ['Seasonal (calendar)'],
      ),
      (
        'rated, seasonal (armyworms, recorded)',
        army,
        ['Low', 'Seasonal (calendar)', army['reason'] as String],
        ['Weather-based'],
      ),
      (
        'no weather rule (loopers, recorded)',
        loopers,
        ['No weather rule for this pest', loopers['reason'] as String],
        ['Weather-based', 'Unavailable', 'Not connected'],
      ),
      (
        // Hand-written in strawberry-weather/wx/rules.py's no_data shape (no county lacks data tonight).
        'no weather data',
        {
          'status': 'ok',
          'county': 'Ventura',
          'pest_group': 'nematodes',
          'name': 'Nematodes',
          'basis': 'weather',
          'risk_status': 'no_data',
          'level': null,
          'message': 'no soil temperature data for this day',
          'missing': ['soil_t7_f'],
        },
        ['No weather data', 'no soil temperature data for this day'],
        ['Weather-based', 'Low'],
      ),
      (
        // strawberry-rag/kb/integration.py when the weather service fails.
        'weather service unavailable',
        {'status': 'unavailable', 'message': 'Regional risk is unavailable right now.', 'error': 'ConnectionError'},
        ['Unavailable'],
        ['Regional risk is unavailable right now.'],
      ),
      (
        'not connected (the contract example)',
        ((jsonDecode(answered) as Map)['risk'] as Map).cast<String, dynamic>(),
        ['Not connected'],
        [],
      ),
      ('missing from the response', null, ['Not connected'], []),
      (
        'answered in an unknown shape',
        {'status': 'ok', 'risk_status': 'something_new', 'message': 'A new kind of answer.'},
        ['Not rated', 'A new kind of answer.'],
        [],
      ),
    ];
    for (final (name, risk, shown, absent) in cases) {
      testWidgets(name, (tester) async {
        phone(tester);
        final app = await services(fakeApi(analyze: answeredWithRisk(risk)));
        await tester.pumpWidget(host(resultFor(app)));
        await tester.pumpAndSettle();
        await tester.scrollUntilVisible(
          find.text('Regional risk today'),
          300,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.pumpAndSettle();
        final row = find.ancestor(of: find.text('Regional risk today'), matching: find.byType(InfoRow));
        Finder inRow(String t) => find.descendant(of: row, matching: find.text(t));
        for (final t in shown) {
          expect(inRow(t), findsOneWidget, reason: t);
        }
        for (final t in [...absent, 'Not connected yet']) {
          expect(inRow(t), findsNothing, reason: t);
        }
      });
    }
  });

  group('share links', () {
    const tricky = 'Mix 1/2 rate & keep pH < 7; 50% "kill" #1 + water = done? Ünïcode 77°F 🍓\nNext line\tand a tab.';

    /// The share text of the answered example with tricky text in step 1, plus [extra] long steps.
    String textWith({int extra = 0}) {
      final j = jsonDecode(answered) as Map<String, dynamic>;
      final advice = j['advice'] as Map<String, dynamic>;
      final steps = (advice['steps'] as List).cast<Map<String, dynamic>>();
      steps.first['text'] = tricky;
      for (var i = 0; i < extra; i++) {
        steps.add({
          'category': 'monitoring',
          'text': 'Long step $i: ${'scout every row & count mites per leaflet (≥ 5/leaf?) ' * 6}end $i.',
          'citations': ['S1'],
        });
      }
      return shareText(AnalyzeResult(j));
    }

    void expectClean(Uri u) {
      final s = u.toString();
      for (final raw in [' ', '\n', '\t', '+', '"', '<', '🍓']) {
        expect(s.contains(raw), isFalse, reason: 'raw ${jsonEncode(raw)} in the link');
      }
      expect(u.fragment, isEmpty); // a "#" in the text does not cut the link
    }

    test('email: subject and body come back exactly, spaces as %20', () {
      final text = textWith();
      expect(text, contains(tricky));
      const subject = 'Strawberry pest check: Spider mites & co. #2';
      final u = emailShareUri(subject, text);
      expect(u.scheme, 'mailto');
      expect(u.queryParameters.keys, ['subject', 'body']); // a "&" in the text adds no parameter
      expect(u.queryParameters['subject'], subject);
      expect(u.queryParameters['body'], text);
      expect(u.toString(), contains('%20'));
      expectClean(u);
    });

    test('WhatsApp: wa.me link with the exact text', () {
      final text = textWith();
      final u = whatsAppShareUri(text);
      expect((u.scheme, u.host), ('https', 'wa.me'));
      expect(u.queryParameters.keys, ['text']);
      expect(u.queryParameters['text'], text);
      expectClean(u);
    });

    test('long advice is shared whole, in IPM order, in both links', () {
      final text = textWith(extra: 40);
      expect(text.length, greaterThan(15000));
      expect(text, contains('end 39.'));
      expect(text.indexOf('Long step 0'), lessThan(text.indexOf('Chemical control (last resort)')));
      expect(emailShareUri('s', text).queryParameters['body'], text);
      expect(whatsAppShareUri(text).queryParameters['text'], text);
    });
  });
}
