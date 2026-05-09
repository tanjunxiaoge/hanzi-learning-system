import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/api_service.dart';
import '../providers/app_state.dart';

class LedgerScreen extends StatefulWidget {
  const LedgerScreen({super.key});

  @override
  State<LedgerScreen> createState() => _LedgerScreenState();
}

class _LedgerScreenState extends State<LedgerScreen> {
  final _api = ApiService();
  List<dynamic>? _records;
  bool _loading = true;
  String _filter = 'all';

  @override
  void initState() {
    super.initState();
    _loadLedger();
  }

  Future<void> _loadLedger() async {
    setState(() => _loading = true);
    try {
      final childId = context.read<AppState>().childId ?? 'child-1';
      _records = await _api.getLedger(childId,
        status: _filter == 'all' ? null : _filter);
    } catch (_) {}
    if (mounted) setState(() => _loading = false);
  }

  Color _statusColor(String status) {
    switch (status) {
      case 'learning': return Colors.blue;
      case 'review': return Colors.orange;
      case 'mastered': return Colors.green;
      default: return Colors.grey;
    }
  }

  String _statusLabel(String status) {
    switch (status) {
      case 'learning': return '学习中';
      case 'review': return '待复习';
      case 'mastered': return '已掌握';
      default: return status;
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Scaffold(
      appBar: AppBar(
        title: const Text('我的台账'),
        backgroundColor: theme.colorScheme.primaryContainer,
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(12),
            child: SegmentedButton<String>(
              segments: const [
                ButtonSegment(value: 'all', label: Text('全部')),
                ButtonSegment(value: 'learning', label: Text('学习中')),
                ButtonSegment(value: 'review', label: Text('待复习')),
                ButtonSegment(value: 'mastered', label: Text('已掌握')),
              ],
              selected: {_filter},
              onSelectionChanged: (s) {
                _filter = s.first;
                _loadLedger();
              },
            ),
          ),
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : _records == null || _records!.isEmpty
                    ? const Center(child: Text('暂无记录'))
                    : ListView.builder(
                        padding: const EdgeInsets.all(12),
                        itemCount: _records!.length,
                        itemBuilder: (_, i) {
                          final r = _records![i];
                          final status = r['status'] ?? 'learning';
                          return Card(
                            margin: const EdgeInsets.only(bottom: 8),
                            child: ListTile(
                              leading: CircleAvatar(
                                backgroundColor: _statusColor(status).withOpacity(0.1),
                                radius: 28,
                                child: Text(
                                  r['character'] ?? '',
                                  style: TextStyle(
                                    fontSize: 24,
                                    fontWeight: FontWeight.bold,
                                    color: _statusColor(status),
                                  ),
                                ),
                              ),
                              title: Row(
                                children: [
                                  Text(r['character'] ?? ''),
                                  const SizedBox(width: 8),
                                  Text(r['pinyin'] ?? '',
                                    style: TextStyle(fontSize: 14, color: Colors.grey.shade600)),
                                ],
                              ),
                              subtitle: Row(
                                children: [
                                  Container(
                                    padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                                    decoration: BoxDecoration(
                                      color: _statusColor(status).withOpacity(0.1),
                                      borderRadius: BorderRadius.circular(4),
                                    ),
                                    child: Text(_statusLabel(status),
                                      style: TextStyle(fontSize: 12, color: _statusColor(status))),
                                  ),
                                  const SizedBox(width: 8),
                                  Text('掌握: ${r['mastery_score']}%',
                                    style: TextStyle(fontSize: 12, color: Colors.grey.shade500)),
                                ],
                              ),
                              trailing: const Icon(Icons.chevron_right),
                            ),
                          );
                        },
                      ),
          ),
        ],
      ),
    );
  }
}
