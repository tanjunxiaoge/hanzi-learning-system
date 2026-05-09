import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

class ApiService {
  static const String baseUrl = 'http://10.0.2.2:8000/api'; // Android emulator
  // static const String baseUrl = 'http://localhost:8000/api'; // iOS simulator

  String? _token;

  Future<String?> get token async {
    if (_token != null) return _token;
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString('access_token');
    return _token;
  }

  Future<void> setToken(String token) async {
    _token = token;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('access_token', token);
  }

  Future<void> clearToken() async {
    _token = null;
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('access_token');
  }

  Future<Map<String, String>> _headers() async {
    final t = await token;
    return {
      'Content-Type': 'application/json',
      if (t != null) 'Authorization': 'Bearer $t',
    };
  }

  Future<Map<String, dynamic>> login(String username, String password) async {
    final res = await http.post(
      Uri.parse('$baseUrl/auth/login/'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'username': username, 'password': password}),
    );
    if (res.statusCode == 200) {
      final data = jsonDecode(res.body);
      await setToken(data['access']);
      return data;
    }
    throw Exception('登录失败');
  }

  Future<Map<String, dynamic>> getTodayStudy(String childId) async {
    final res = await http.get(
      Uri.parse('$baseUrl/learning/child/$childId/today-study/'),
      headers: await _headers(),
    );
    return jsonDecode(res.body);
  }

  Future<void> submitFeedback(String childId, int recordId, bool isKnown, int quality) async {
    await http.post(
      Uri.parse('$baseUrl/learning/child/$childId/records/$recordId/feedback/'),
      headers: await _headers(),
      body: jsonEncode({'is_known': isKnown, 'quality': quality}),
    );
  }

  Future<Map<String, dynamic>> generateTest(String childId, {int count = 10}) async {
    final res = await http.post(
      Uri.parse('$baseUrl/testing/child/$childId/generate/'),
      headers: await _headers(),
      body: jsonEncode({'question_count': count}),
    );
    return jsonDecode(res.body);
  }

  Future<Map<String, dynamic>> submitTest(String childId, int testId, List<Map<String, dynamic>> answers) async {
    final res = await http.post(
      Uri.parse('$baseUrl/testing/child/$childId/submit/'),
      headers: await _headers(),
      body: jsonEncode({'test_id': testId, 'answers': answers}),
    );
    return jsonDecode(res.body);
  }

  Future<List<dynamic>> getLedger(String childId, {String? status}) async {
    var url = '$baseUrl/learning/child/$childId/ledger/';
    if (status != null) url += '?status=$status';
    final res = await http.get(Uri.parse(url), headers: await _headers());
    final data = jsonDecode(res.body);
    return data['results'] ?? data;
  }

  Future<Map<String, dynamic>> getRewardProfile(String childId) async {
    final res = await http.get(
      Uri.parse('$baseUrl/rewards/child/$childId/profile/'),
      headers: await _headers(),
    );
    return jsonDecode(res.body);
  }

  Future<Map<String, dynamic>> checkin(String childId) async {
    final res = await http.post(
      Uri.parse('$baseUrl/rewards/child/$childId/checkin/'),
      headers: await _headers(),
    );
    return jsonDecode(res.body);
  }
}
