import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import 'api/client.dart';

/// Quick picks for the county (the regional-risk input); any other county can be typed.
const counties = [
  'Monterey',
  'Santa Cruz',
  'Santa Barbara',
  'San Luis Obispo',
  'Ventura',
  'Orange',
  'San Diego',
  'Fresno',
];

/// Build-time server for app builds (`--dart-define=API_BASE=https://…/`). The web build leaves it empty and
/// talks to the site it was loaded from (server/site.py forwards the API paths).
const _buildBase = String.fromEnvironment('API_BASE');

/// What the grower sets: the county (for the regional risk).
class Settings extends ChangeNotifier {
  Settings._(this._prefs, this._http);

  final SharedPreferences _prefs;
  final http.Client? _http;

  /// Shared with the scan history.
  SharedPreferences get prefs => _prefs;

  /// [inner] replaces the HTTP client (tests).
  static Future<Settings> load({http.Client? inner}) async => Settings._(await SharedPreferences.getInstance(), inner);

  String get county => _prefs.getString('county') ?? 'Ventura';

  Future<void> setCounty(String county) async {
    await _prefs.setString('county', county);
    notifyListeners();
  }

  /// The API root this app talks to.
  Uri get base {
    var s = _buildBase;
    if (s.isEmpty) {
      final o = Uri.base;
      return kIsWeb
          ? Uri(scheme: o.scheme, host: o.host, port: o.port, path: '/')
          : Uri.parse('http://127.0.0.1:8010/');
    }
    if (!s.endsWith('/')) s = '$s/';
    return Uri.parse(s);
  }

  AdvisorClient client() => AdvisorClient(base: base, inner: _http);
}
