import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/api_service.dart';
import '../providers/app_state.dart';

class StudyScreen extends StatefulWidget {
  const StudyScreen({super.key});

  @override
  State<StudyScreen> createState() => _StudyScreenState();
}

class _StudyScreenState extends State<StudyScreen> {
  final _api = ApiService();
  Map<String, dynamic>? _todayData;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadTodayStudy();
  }

  Future<void> _loadTodayStudy() async {
    setState(() => _loading = true);
    try {
      final childId = context.read<AppState>().childId ?? 'child-1';
      _todayData = await _api.getTodayStudy(childId);
    } catch (_) {}
    if (mounted) setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Scaffold(
      appBar: AppBar(
        title: const Text('今日学习'),
        backgroundColor: theme.colorScheme.primaryContainer,
      ),
      body: RefreshIndicator(
        onRefresh: _loadTodayStudy,
        child: _loading
            ? const Center(child: CircularProgressIndicator())
            : _todayData == null
                ? const Center(child: Text('加载失败，下拉重试'))
                : ListView(
                    padding: const EdgeInsets.all(16),
                    children: [
                      _buildSection('新字学习', _todayData!['new_chars'] ?? [],
                          Colors.blue),
                      const SizedBox(height: 20),
                      _buildSection('待复习', _todayData!['review_chars'] ?? [],
                          Colors.orange),
                    ],
                  ),
      ),
    );
  }

  Widget _buildSection(String title, List<dynamic> items, Color color) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(title, style: TextStyle(
          fontSize: 20, fontWeight: FontWeight.bold, color: color)),
        const SizedBox(height: 12),
        if (items.isEmpty)
          const Card(
            child: Padding(
              padding: EdgeInsets.all(24),
              child: Center(child: Text('暂无内容')),
            ),
          )
        else
          ...items.map((item) => _buildCharCard(item)),
      ],
    );
  }

  Widget _buildCharCard(Map<String, dynamic> item) {
    final isReview = item.containsKey('mastery_score');
    final character = item['character'] ?? '';
    final pinyin = item['pinyin'] ?? '';
    final words = item['example_words'] ?? [];

    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: () => _showCharDetail(item),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              Container(
                width: 64, height: 64,
                decoration: BoxDecoration(
                  color: isReview ? Colors.orange.shade50 : Colors.blue.shade50,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Center(
                  child: Text(character,
                    style: const TextStyle(fontSize: 32, fontWeight: FontWeight.bold)),
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(pinyin, style: TextStyle(
                      fontSize: 16, color: Colors.grey.shade600)),
                    if (words is List && words.isNotEmpty)
                      Text(words.take(2).join('、'),
                        style: TextStyle(fontSize: 14, color: Colors.grey.shade500)),
                    if (isReview)
                      LinearProgressIndicator(
                        value: (item['mastery_score'] ?? 0) / 100,
                        backgroundColor: Colors.grey.shade200,
                        color: Colors.orange,
                      ),
                  ],
                ),
              ),
              const Icon(Icons.chevron_right, color: Colors.grey),
            ],
          ),
        ),
      ),
    );
  }

  void _showCharDetail(Map<String, dynamic> item) {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (_) => Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.center,
          children: [
            Text(item['character'] ?? '',
              style: const TextStyle(fontSize: 64, fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            Text(item['pinyin'] ?? '',
              style: TextStyle(fontSize: 24, color: Colors.grey.shade600)),
            const SizedBox(height: 16),
            const Text('示例词语',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              children: (item['example_words'] as List<dynamic>? ?? [])
                  .map((w) => Chip(label: Text(w.toString())))
                  .toList(),
            ),
            const SizedBox(height: 24),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
              children: [
                ElevatedButton.icon(
                  onPressed: () => Navigator.pop(context),
                  icon: const Icon(Icons.thumb_down),
                  label: const Text('不认识'),
                  style: ElevatedButton.styleFrom(backgroundColor: Colors.red.shade100),
                ),
                ElevatedButton.icon(
                  onPressed: () => Navigator.pop(context),
                  icon: const Icon(Icons.thumb_up),
                  label: const Text('认识了'),
                  style: ElevatedButton.styleFrom(backgroundColor: Colors.green.shade100),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
