import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';

import 'package:http/http.dart' as http;

import '../replay.dart';
import 'models.dart';

/// A failure the grower can act on; [message] is shown as is.
class AdvisorError implements Exception {
  AdvisorError(this.message);

  final String message;

  @override
  String toString() => message;
}

/// HTTP client for the strawberry-rag API: the examples in /demo and the app's keyless /app-api/analyze.
class AdvisorClient {
  AdvisorClient({required this.base, http.Client? inner}) : _http = inner ?? http.Client();

  /// API root, e.g. https://xyz.trycloudflare.com/ (always ends with a slash).
  final Uri base;
  final http.Client _http;

  Uri _u(String path) => base.resolve(path);

  Future<List<Sample>> samples() async {
    final r = await _http.get(_u('demo/demo.json')).timeout(const Duration(seconds: 10));
    if (r.statusCode != 200) return const [];
    return ((_json(r)['photos'] as List?) ?? const []).whereType<Map>().map((e) => Sample(e.cast())).toList();
  }

  Uri sampleUrl(Sample s) => _u(s.file);

  Future<Uint8List> sampleBytes(Sample s) async {
    final r = await _http.get(sampleUrl(s)).timeout(const Duration(seconds: 20));
    if (r.statusCode != 200) throw AdvisorError('The sample photo could not be loaded (${r.statusCode}).');
    return r.bodyBytes;
  }

  /// POST /app-api/analyze with a photo (no access key). The advisor double-checks answers with doses, so allow
  /// two minutes. (The replay build calls [replayAnswer] instead.)
  Future<AnalyzeResult> analyze(Uint8List photo, {required String filename, String county = ''}) async {
    final req = http.MultipartRequest('POST', _u('app-api/analyze'))
      ..files.add(http.MultipartFile.fromBytes('photo', photo, filename: filename));
    if (county.isNotEmpty) req.fields['county'] = county;
    final http.Response r;
    try {
      r = await http.Response.fromStream(await _http.send(req).timeout(const Duration(seconds: 120)));
    } on TimeoutException {
      throw AdvisorError('The advisor took longer than two minutes. Try again.');
    } catch (_) {
      throw AdvisorError("Can't reach the advisor. Check your connection and try again.");
    }
    return AnalyzeResult(_json(r));
  }

  /// The replay build's answer: the recorded response of a sample photo (`replay/<slug>.json`, a static file next
  /// to the build). Any other photo gets [replayOnlySamples]; nothing is sent anywhere.
  Future<AnalyzeResult> replayAnswer(String? sample) async {
    if (sample == null || sample.isEmpty) throw AdvisorError(replayOnlySamples);
    final http.Response r;
    try {
      r = await _http.get(_u('replay/$sample.json')).timeout(const Duration(seconds: 10));
    } catch (_) {
      throw AdvisorError(replayOnlySamples);
    }
    if (r.statusCode != 200) throw AdvisorError(replayOnlySamples);
    return AnalyzeResult(_json(r));
  }

  Map<String, dynamic> _json(http.Response r) {
    Map<String, dynamic> body = const {};
    try {
      final d = jsonDecode(utf8.decode(r.bodyBytes));
      if (d is Map) body = d.cast();
    } on FormatException {
      // Fall through to the status code message.
    }
    if (r.statusCode == 401) throw AdvisorError('The photo check is closed right now. Try again later.');
    if (r.statusCode == 413) throw AdvisorError('The photo is larger than 10 MB. Choose a smaller one.');
    if (r.statusCode == 429) {
      throw AdvisorError(body['detail']?.toString() ?? 'Too many requests in a minute. Wait a moment and try again.');
    }
    if (r.statusCode != 200) {
      throw AdvisorError(body['detail']?.toString() ?? 'The advisor answered ${r.statusCode}. Try again in a minute.');
    }
    return body;
  }
}
