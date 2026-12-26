// Copyright (c) 2026 Luke Switzer
// SPDX-License-Identifier: MIT

import 'dart:io';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:oui_spy/core/ota/ota_signature.dart';

const _vectorHex =
    'e94f55492d535059204f5441207369676e6174757265207465737420766563746f72'
    '4f534731'
    '163c5f16034d5cd0b825a37bf808f3d4a79d0647e504406c2b92671c3e2330d4'
    'f987d54a616573677eb665ca43997a16ac66fa56ad0ee2a7cdf371ef19e974c0';

Uint8List _vector() {
  final out = Uint8List(_vectorHex.length ~/ 2);
  for (var i = 0; i < out.length; i++) {
    out[i] = int.parse(_vectorHex.substring(i * 2, i * 2 + 2), radix: 16);
  }
  return out;
}

void main() {
  test('accepts an image signed by sign_ota.py', () {
    expect(OtaSignature.verify(_vector()), isTrue);
  });

  test('refuses a changed image', () {
    final v = _vector();
    v[5] ^= 1;
    expect(OtaSignature.verify(v), isFalse);
  });

  test('refuses a changed signature', () {
    final v = _vector();
    v[v.length - 1] ^= 1;
    expect(OtaSignature.verify(v), isFalse);
  });

  test('refuses an image with no trailer', () {
    final v = _vector();
    expect(OtaSignature.verify(Uint8List.sublistView(v, 0, v.length - OtaSignature.trailerLen)), isFalse);
  });

  test('refuses a changed trailer marker', () {
    final v = _vector();
    v[v.length - OtaSignature.trailerLen] ^= 1;
    expect(OtaSignature.verify(v), isFalse);
  });

  test('refuses zero signature values', () {
    final v = _vector();
    v.fillRange(v.length - 64, v.length, 0);
    expect(OtaSignature.verify(v), isFalse);
  });

  test('app key matches the firmware key', () {
    final header = File('../src/ota_pubkey.h').readAsStringSync();
    final firmwareKey = RegExp(r'0x([0-9a-fA-F]{2})')
        .allMatches(header)
        .map((m) => int.parse(m.group(1)!, radix: 16))
        .toList();
    expect(firmwareKey, OtaSignature.publicKey);
  });
}
