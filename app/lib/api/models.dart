/// Typed views of the strawberry-rag API responses.
/// Contract: strawberry-rag/contracts/analyze_response.schema.json. Parsing is lenient: new optional fields may appear, and missing ones fall back to empty values.
library;

String _s(Object? v) => v == null ? '' : v.toString();
Map<String, dynamic> _m(Object? v) => v is Map ? v.cast<String, dynamic>() : const {};
List<Map<String, dynamic>> _l(Object? v) =>
    v is List ? v.whereType<Map>().map((e) => e.cast<String, dynamic>()).toList() : const [];

/// Every status of POST /analyze.
enum Status {
  answered,
  sourcesOnly,
  notFound,
  lowConfidence,
  healthy,
  unknownLabel,
  retakePhoto,
  photoRequired,
  visionUnavailable,
  visionNotConnected,
  other;

  static Status parse(String s) =>
      const {
        'answered': answered,
        'sources_only': sourcesOnly,
        'not_found': notFound,
        'low_confidence': lowConfidence,
        'healthy': healthy,
        'unknown_label': unknownLabel,
        'retake_photo': retakePhoto,
        'photo_required': photoRequired,
        'vision_unavailable': visionUnavailable,
        'vision_not_connected': visionNotConnected,
      }[s] ??
      other;

  /// The advisor ran and produced guidance (steps and/or sources).
  bool get hasAdvice => this == answered || this == sourcesOnly;
}

class Diagnosis {
  Diagnosis(Map<String, dynamic> j)
    : label = _s(j['label']),
      confidence = (j['confidence'] as num?)?.toDouble() ?? 0,
      displayName = _s(j['display_name']),
      unfamiliar = j['unfamiliar'] == true;

  final String label, displayName;
  final double confidence;

  /// The vision familiarity gate: the photo is unlike the training photos.
  final bool unfamiliar;
}

class AdviceStep {
  AdviceStep(Map<String, dynamic> j)
    : category = _s(j['category']),
      text = _s(j['text']),
      citations = (j['citations'] as List?)?.map(_s).toList() ?? const [],
      support = _s(j['support']),
      supportNote = _s(j['support_note']);

  final String category, text, support, supportNote;
  final List<String> citations;
  bool get partial => support == 'partial';
}

class Source {
  Source(Map<String, dynamic> j)
    : id = _s(j['id']),
      url = _s(j['url']),
      title = _s(j['title']),
      section = _s(j['section']),
      updated = _s(j['updated']),
      excerpt = _s(j['excerpt']);

  final String id, url, title, section, updated, excerpt;
}

class Expert {
  Expert(Map<String, dynamic> j)
    : recommended = j['recommended'] == true,
      reason = _s(j['reason']),
      contact = _s(j['contact']);

  final bool recommended;
  final String reason, contact;
}

/// A JH product entry, passed through from jh_products.yaml (format: jh_products.schema.json).
class Product {
  Product(this.raw);

  final Map<String, dynamic> raw;
  String get name => _s(raw['name']);
  String get detail => _s(raw['active_ingredient'] ?? raw['use']);
  String get rate => _s(raw['rate']);
}

/// `risk` of /analyze: `status` is the RAG's link to the weather service (ok / not_connected / unavailable); with
/// `ok`, the weather service's own fields follow: `risk_status` (rated / no_rule / no_data), `level`, `basis`
/// (weather / seasonal / none), `reason`, `message`.
class Risk {
  Risk(Map<String, dynamic> j)
    : status = _s(j['status']),
      riskStatus = _s(j['risk_status']),
      level = _s(j['level']),
      basis = _s(j['basis']),
      reason = _s(j['reason']),
      message = _s(j['message']),
      mock = j['mock'] == true;

  final String status, riskStatus, level, basis, reason, message;
  final bool mock;

  /// The service's explanation: `reason`, else `message`.
  String get why => reason.isNotEmpty ? reason : message;
}

/// The advisor's answer, inside /analyze's `advice`.
class Advice {
  Advice(this.raw)
    : status = Status.parse(_s(raw['status'])),
      message = _s(raw['message']),
      expert = Expert(_m(raw['talk_to_expert']));

  final Map<String, dynamic> raw;
  final Status status;
  final String message;
  final Expert expert;

  List<AdviceStep> get steps => _l(raw['steps']).map(AdviceStep.new).toList();
  List<Source> get sources => _l(raw['sources'] ?? raw['closest_sources']).map(Source.new).toList();
  String get confirmInField => _s(raw['confirm_in_field']);
  List<String> get warnings => (raw['warnings'] as List?)?.map(_s).toList() ?? const [];
  List<Product> get products => _l(raw['jh_products']).map(Product.new).toList();
  String get productsNote => _s(raw['jh_products_note']);
  bool get cached => raw['cached'] == true;
  String get writer {
    final llm = _m(raw['llm']);
    return llm.isEmpty ? '' : '${_s(llm['model'])} via ${_s(llm['provider'])}';
  }
}

/// POST /app-api/analyze (same as /analyze).
class AnalyzeResult {
  AnalyzeResult(this.raw)
    : status = Status.parse(_s(raw['status'])),
      message = _s(raw['message']),
      county = _s(raw['county']),
      requestId = _s(raw['request_id']),
      receivedAt = DateTime.tryParse(_s(raw['received_at']))?.toLocal(),
      diagnosis = raw['diagnosis'] is Map ? Diagnosis(_m(raw['diagnosis'])) : null,
      risk = raw['risk'] is Map ? Risk(_m(raw['risk'])) : null,
      expert = Expert(_m(raw['talk_to_expert'])),
      advice = Advice(_m(raw['advice']));

  final Map<String, dynamic> raw;
  final Status status;
  final String message, county, requestId;
  final DateTime? receivedAt;
  final Diagnosis? diagnosis;
  final Risk? risk;
  final Expert expert;
  final Advice advice;
}

/// One entry of /demo/demo.json (sample photos with their licenses).
class Sample {
  Sample(Map<String, dynamic> j)
    : slug = _s(j['slug']),
      file = _s(j['file']),
      caption = _s(j['caption']),
      attribution = _s(j['attribution']),
      onStrawberry = j['strawberry_context'] == true;

  final String slug, file, caption, attribution;
  final bool onStrawberry;
}
