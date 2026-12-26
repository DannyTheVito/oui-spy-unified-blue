// Copyright (c) 2026 Luke Switzer
// SPDX-License-Identifier: MIT

import 'dart:typed_data';

import 'package:pointycastle/export.dart';

class OtaSignature {
  static const int _sigLen = 64;
  static const int trailerLen = 4 + _sigLen;
  static const List<int> _magic = [0x4F, 0x53, 0x47, 0x31];

  static const List<int> publicKey = [
    0x04,
    0xd7, 0xdd, 0x6d, 0x90, 0xf0, 0x6a, 0x93, 0x56, 0x52, 0xf6, 0x30, 0x93, 0x1d, 0x4a, 0x2d, 0x7c,
    0x91, 0x29, 0x15, 0x7e, 0x76, 0x03, 0x32, 0xc0, 0xea, 0x9f, 0xa1, 0x7f, 0x2f, 0x40, 0x68, 0xd8,
    0xdf, 0x01, 0x75, 0x1b, 0x0c, 0x08, 0x03, 0x39, 0x06, 0x09, 0x73, 0xcd, 0xa8, 0x02, 0xf4, 0xa4,
    0xd4, 0xae, 0xb3, 0x62, 0xb3, 0xaf, 0xb9, 0x88, 0xd2, 0x01, 0x3a, 0x61, 0x38, 0xba, 0xeb, 0x4d,
  ];

  static BigInt _unsigned(List<int> bytes) =>
      bytes.fold(BigInt.zero, (value, b) => (value << 8) | BigInt.from(b));

  static bool verify(Uint8List file) {
    if (file.length <= trailerLen) return false;
    final imageLen = file.length - trailerLen;
    for (var i = 0; i < _magic.length; i++) {
      if (file[imageLen + i] != _magic[i]) return false;
    }
    final sigStart = imageLen + _magic.length;
    return verifyDetached(
      Uint8List.sublistView(file, 0, imageLen),
      Uint8List.sublistView(file, sigStart),
    );
  }

  static bool verifyDetached(Uint8List message, Uint8List rs, {List<int> key = publicKey}) {
    if (rs.length != _sigLen) return false;
    final domain = ECCurve_secp256r1();
    final point = domain.curve.decodePoint(key);
    if (point == null) return false;
    final signer = ECDSASigner(SHA256Digest())
      ..init(false, PublicKeyParameter<ECPublicKey>(ECPublicKey(point, domain)));
    return signer.verifySignature(
      message,
      ECSignature(
        _unsigned(Uint8List.sublistView(rs, 0, _sigLen ~/ 2)),
        _unsigned(Uint8List.sublistView(rs, _sigLen ~/ 2)),
      ),
    );
  }
}
