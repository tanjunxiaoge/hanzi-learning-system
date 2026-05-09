import 'package:flutter/material.dart';

class AppState extends ChangeNotifier {
  String? _token;
  String? _childId;
  String? _childName;
  int _currentPoints = 0;
  int _consecutiveDays = 0;

  bool get isLoggedIn => _token != null;
  String? get childId => _childId;
  String? get childName => _childName;
  int get currentPoints => _currentPoints;
  int get consecutiveDays => _consecutiveDays;

  void login(String token, String childId, String childName) {
    _token = token;
    _childId = childId;
    _childName = childName;
    notifyListeners();
  }

  void logout() {
    _token = null;
    _childId = null;
    _childName = null;
    notifyListeners();
  }

  void updatePoints(int points, int days) {
    _currentPoints = points;
    _consecutiveDays = days;
    notifyListeners();
  }
}
