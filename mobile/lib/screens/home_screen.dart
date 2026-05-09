import 'package:flutter/material.dart';
import 'study_screen.dart';
import 'test_screen.dart';
import 'ledger_screen.dart';
import 'rewards_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _currentIndex = 0;

  final _screens = const [
    StudyScreen(),
    TestScreen(),
    LedgerScreen(),
    RewardsScreen(),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _screens[_currentIndex],
      bottomNavigationBar: NavigationBar(
        selectedIndex: _currentIndex,
        onDestinationSelected: (i) => setState(() => _currentIndex = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.menu_book), label: '学一学'),
          NavigationDestination(icon: Icon(Icons.quiz), label: '测一测'),
          NavigationDestination(icon: Icon(Icons.book), label: '我的台账'),
          NavigationDestination(icon: Icon(Icons.star), label: '激励园地'),
        ],
      ),
    );
  }
}
