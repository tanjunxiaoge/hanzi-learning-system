import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/api_service.dart';
import '../providers/app_state.dart';

class RewardsScreen extends StatefulWidget {
  const RewardsScreen({super.key});

  @override
  State<RewardsScreen> createState() => _RewardsScreenState();
}

class _RewardsScreenState extends State<RewardsScreen> {
  final _api = ApiService();
  Map<String, dynamic>? _profile;
  bool _loading = true;
  bool _checkingIn = false;

  @override
  void initState() {
    super.initState();
    _loadProfile();
  }

  Future<void> _loadProfile() async {
    setState(() => _loading = true);
    try {
      final childId = context.read<AppState>().childId ?? 'child-1';
      _profile = await _api.getRewardProfile(childId);
    } catch (_) {}
    if (mounted) setState(() => _loading = false);
  }

  Future<void> _checkin() async {
    setState(() => _checkingIn = true);
    try {
      final childId = context.read<AppState>().childId ?? 'child-1';
      final result = await _api.checkin(childId);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(result['message'] ?? '签到成功!')));
      }
      await _loadProfile();
    } catch (_) {}
    if (mounted) setState(() => _checkingIn = false);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Scaffold(
      appBar: AppBar(
        title: const Text('激励园地'),
        backgroundColor: theme.colorScheme.primaryContainer,
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: _loadProfile,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  // Points Card
                  Card(
                    color: Colors.amber.shade50,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
                    child: Padding(
                      padding: const EdgeInsets.all(24),
                      child: Column(
                        children: [
                          const Icon(Icons.stars, size: 48, color: Colors.amber),
                          const SizedBox(height: 8),
                          Text('${_profile?['total_points'] ?? 0}',
                            style: const TextStyle(fontSize: 48, fontWeight: FontWeight.bold)),
                          const Text('总积分', style: TextStyle(fontSize: 16, color: Colors.grey)),
                          const SizedBox(height: 12),
                          Text('连续签到 ${_profile?['consecutive_days'] ?? 0} 天',
                            style: const TextStyle(fontSize: 14)),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                  // Check-in Button
                  SizedBox(
                    width: double.infinity,
                    height: 56,
                    child: ElevatedButton.icon(
                      onPressed: _checkingIn ? null : _checkin,
                      icon: const Icon(Icons.how_to_reg),
                      label: Text(_checkingIn ? '签到中...' : '每日签到'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.green,
                        foregroundColor: Colors.white,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(16)),
                        textStyle: const TextStyle(fontSize: 18),
                      ),
                    ),
                  ),
                  const SizedBox(height: 24),
                  // Badges
                  Text('我的徽章', style: TextStyle(
                    fontSize: 20, fontWeight: FontWeight.bold,
                    color: theme.colorScheme.primary)),
                  const SizedBox(height: 12),
                  if (_profile?['badges'] != null &&
                      (_profile!['badges'] as List).isNotEmpty)
                    Wrap(
                      spacing: 12,
                      runSpacing: 12,
                      children: (_profile!['badges'] as List).map((badge) {
                        return Chip(
                          avatar: const Icon(Icons.emoji_events, color: Colors.amber),
                          label: Text(badge['name'] ?? ''),
                          backgroundColor: Colors.amber.shade50,
                          padding: const EdgeInsets.all(8),
                        );
                      }).toList(),
                    )
                  else
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(24),
                        child: Column(
                          children: [
                            Icon(Icons.emoji_events, size: 48, color: Colors.grey.shade300),
                            const SizedBox(height: 8),
                            Text('还没有获得徽章',
                              style: TextStyle(color: Colors.grey.shade500)),
                            const Text('继续学习来获得徽章吧!',
                              style: TextStyle(color: Colors.grey.shade400, fontSize: 12)),
                          ],
                        ),
                      ),
                    ),
                ],
              ),
            ),
    );
  }
}
