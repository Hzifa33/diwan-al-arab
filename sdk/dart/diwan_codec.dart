import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

/// Diwan Al-Arab (ديوان العرب) — Lossless 1-byte Arabic (`arabic1b`) codec & Arabic normalizer
/// for Dart & Flutter apps using the Compact SQLite edition (`diwan-al-arab-compact.db.xz`).
///
/// Encoding layout:
///  - `0x00..0x7E` -> ASCII directly (including `\t` between hemistichs and `\n` between verses)
///  - `0x80..0xFF` -> Arabic Unicode block `U+0600..U+067F`
///  - `0x7F <len> <utf8...>` -> escape sequence for any other Unicode codepoint
class DiwanCodec {
  DiwanCodec._();

  static final RegExp _diacriticsRe = RegExp(
    r'[\u0610-\u061A\u061C\u064B-\u065F\u0670\u06D6-\u06ED\u0640\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]',
  );
  static final RegExp _nonArabicRe = RegExp(r'[^\u0621-\u064A0-9\s]+');
  static final RegExp _multiSpaceRe = RegExp(r'\s+');

  static String normalizeArabic(String text) {
    if (text.isEmpty) return '';
    var s = text.replaceAll(_diacriticsRe, '');
    s = s
        .replaceAll('أ', 'ا')
        .replaceAll('إ', 'ا')
        .replaceAll('آ', 'ا')
        .replaceAll('ٱ', 'ا')
        .replaceAll('ى', 'ي')
        .replaceAll('ی', 'ي')
        .replaceAll('ة', 'ه')
        .replaceAll('ک', 'ك');
    return s.replaceAll(_nonArabicRe, ' ').replaceAll(_multiSpaceRe, ' ').trim();
  }

  static String unpack(Uint8List data, [int offset = 0, int? length]) {
    final end = length == null ? data.length : offset + length;
    if (offset < 0 || end > data.length || offset >= end) return '';
    final sb = StringBuffer();
    var i = offset;
    while (i < end) {
      final b = data[i];
      if (b < 0x7F) {
        sb.writeCharCode(b);
        i++;
      } else if (b >= 0x80) {
        sb.writeCharCode(0x0600 + (b & 0x7F));
        i++;
      } else {
        if (i + 1 >= end) break;
        final ln = data[i + 1];
        final sliceEnd = (i + 2 + ln <= end) ? i + 2 + ln : end;
        sb.write(utf8.decode(Uint8List.sublistView(data, i + 2, sliceEnd)));
        i = sliceEnd;
      }
    }
    return sb.toString();
  }

  static bool _isZlib(Uint8List blob) {
    if (blob.length < 2) return false;
    final cmf = blob[0];
    final flg = blob[1];
    return (cmf & 0x0F) == 8 && (((cmf << 8) | flg) % 31) == 0;
  }

  static Uint8List decodeBlock(Uint8List rawBlob, {required bool isRaw}) {
    if (isRaw || !_isZlib(rawBlob)) return rawBlob;
    final decoded = zlib.decode(rawBlob);
    return decoded is Uint8List ? decoded : Uint8List.fromList(decoded);
  }

  static String decodeBio(Uint8List? bioZ) {
    if (bioZ == null || bioZ.isEmpty) return '';
    if (_isZlib(bioZ)) {
      final decoded = zlib.decode(bioZ);
      final bytes = decoded is Uint8List ? decoded : Uint8List.fromList(decoded);
      return unpack(bytes);
    }
    return unpack(bioZ);
  }
}
