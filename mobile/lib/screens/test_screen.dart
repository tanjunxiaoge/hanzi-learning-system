import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/api_service.dart';
import '../providers/app_state.dart';

class TestScreen extends StatefulWidget {
  const TestScreen({super.key});

  @override
  State<TestScreen> createState() => _TestScreenState();
}

class _TestScreenState extends State<TestScreen> {
  final _api = ApiService();
  List<dynamic>? _questions;
  Map<String, dynamic>? _result;
  Map<int, String> _answers = {};
  int _currentIndex = 0;
  bool _loading = false;
  int? _testId;

  Future<void> _startTest() async {
    setState(() => _loading = true);
    try {
      final childId = context.read<AppState>().childId ?? 'child-1';
      final data = await _api.generateTest(childId, count: 10);
      _testId = data['test_id'];
      _questions = data['questions'];
      _result = null;
      _answers = {};
      _currentIndex = 0;
    } catch (_) {}
    if (mounted) setState(() => _loading = false);
  }

  Future<void> _submitTest() async {
    setState(() => _loading = true);
    try {
      final childId = context.read<AppState>().childId ?? 'child-1';
      final answers = _questions!.map((q) => {
        'hanzi_id': q['hanzi_id'],
        'answer': _answers[q['hanzi_id']] ?? '',
        'question_type': q['question_type'],
      }).toList();
      _result = await _api.submitTest(childId, _testId!, answers);
    } catch (_) {}
    if (mounted) setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Scaffold(
      appBar: AppBar(
        title: const Text('趣味测试'),
        backgroundColor: theme.colorScheme.primaryContainer,
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _result != null
              ? _buildResult()
              : _questions != null
                  ? _buildQuestion()
                  : _buildStartScreen(),
    );
  }

  Widget _buildStartScreen() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.quiz, size: 80, color: Colors.grey.shade300),
          const SizedBox(height: 16),
          Text('准备好了吗？', style: TextStyle(
            fontSize: 24, color: Colors.grey.shade600)),
          const SizedBox(height: 8),
          Text('来测测你的汉字水平吧！',
            style: TextStyle(color: Colors.grey.shade500)),
          const SizedBox(height: 32),
          ElevatedButton.icon(
            onPressed: _startTest,
            icon: const Icon(Icons.play_arrow),
            label: const Text('开始测试'),
            style: ElevatedButton.styleFrom(
              padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 16),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildQuestion() {
    final q = _questions![_currentIndex];
    final options = q['options'] as List<dynamic>? ?? [];
    final hanziId = q['hanzi_id'] as int;

    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        children: [
          LinearProgressIndicator(
            value: (_currentIndex + 1) / _questions!.length),
          const SizedBox(height: 8),
          Text('第 ${_currentIndex + 1} / ${_questions!.length} 题',
            style: TextStyle(color: Colors.grey.shade600)),
          const Spacer(),
          Text(q['prompt'] ?? '', style: const TextStyle(fontSize: 20),
            textAlign: TextAlign.center),
          const SizedBox(height: 32),
          if (q['question_type'] == 'listen')
            IconButton(
              icon: const Icon(Icons.volume_up, size: 48),
              onPressed: () {
                // Play audio - integrate flutter_tts or audio_player
              },
            ),
          if (q['image_url'] != null && q['image_url'].toString().isNotEmpty)
            Container(
              width: 150, height: 150,
              decoration: BoxDecoration(
                color: Colors.grey.shade100,
                borderRadius: BorderRadius.circular(12),
              ),
              child: const Icon(Icons.image, size: 64, color: Colors.grey),
            ),
          const SizedBox(height: 32),
          if (options.isNotEmpty)
            ...options.map((opt) => Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: SizedBox(
                width: double.infinity,
                child: OutlinedButton(
                  onPressed: () => setState(() => _answers[hanziId] = opt.toString()),
                  style: OutlinedButton.styleFrom(
                    padding: const EdgeInsets.all(16),
                    backgroundColor: _answers[hanziId] == opt
                        ? Colors.orange.shade100 : null,
                    side: BorderSide(
                      color: _answers[hanziId] == opt
                          ? Colors.orange : Colors.grey.shade300,
                      width: 2,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12)),
                  ),
                  child: Text(opt.toString(),
                    style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w600)),
                ),
              ),
            )),
          const Spacer(),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              if (_currentIndex > 0)
                TextButton.icon(
                  onPressed: () => setState(() => _currentIndex--),
                  icon: const Icon(Icons.arrow_back),
                  label: const Text('上一题'),
                )
              else const SizedBox(),
              ElevatedButton(
                onPressed: () {
                  if (_currentIndex < _questions!.length - 1) {
                    setState(() => _currentIndex++);
                  } else {
                    _submitTest();
                  }
                },
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 12),
                ),
                child: Text(_currentIndex < _questions!.length - 1 ? '下一题' : '提交'),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildResult() {
    final score = _result!['total_score'] ?? 0;
    final correct = _result!['correct_count'] ?? 0;
    final total = _result!['total_questions'] ?? 0;
    final incorrect = _result!['incorrect_chars'] as List<dynamic>? ?? [];

    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(
            score >= 80 ? Icons.celebration : Icons.sentiment_neutral,
            size: 80,
            color: score >= 80 ? Colors.green : Colors.orange,
          ),
          const SizedBox(height: 16),
          Text('测试完成!',
            style: TextStyle(fontSize: 28, fontWeight: FontWeight.bold,
              color: Theme.of(context).colorScheme.primary)),
          const SizedBox(height: 8),
          Text('得分: $score%  ($correct/$total)',
            style: const TextStyle(fontSize: 20)),
          if (incorrect.isNotEmpty) ...[
            const SizedBox(height: 24),
            const Text('需要复习的字:',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              children: incorrect.map((item) => Chip(
                label: Text(item['character'] ?? '',
                  style: const TextStyle(fontSize: 18)),
                backgroundColor: Colors.red.shade50,
              )).toList(),
            ),
          ],
          const SizedBox(height: 32),
          ElevatedButton.icon(
            onPressed: () => setState(() {
              _questions = null;
              _result = null;
            }),
            icon: const Icon(Icons.refresh),
            label: const Text('再来一次'),
            style: ElevatedButton.styleFrom(
              padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 16),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            ),
          ),
        ],
      ),
    );
  }
}
