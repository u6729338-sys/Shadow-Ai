import 'package:flutter/material.dart';

void main() {
  runApp(const ShadowApp());
}

class ShadowApp extends StatelessWidget {
  const ShadowApp({super.key});

  @override
  Widget build(BuildContext context) {
    const background = Color(0xFF090B12);
    const panel = Color(0xFF121622);
    const accent = Color(0xFF8B7CFF);

    return MaterialApp(
      title: 'SHADOW AI',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        scaffoldBackgroundColor: background,
        colorScheme: const ColorScheme.dark(
          primary: accent,
          secondary: Color(0xFF57D6C7),
          surface: panel,
        ),
        inputDecorationTheme: InputDecorationTheme(
          filled: true,
          fillColor: panel,
          hintStyle: const TextStyle(color: Color(0xFF858B9B)),
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(18),
            borderSide: BorderSide.none,
          ),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(18),
            borderSide: const BorderSide(color: Color(0xFF252B3A)),
          ),
          focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(18),
            borderSide: const BorderSide(color: accent, width: 1.4),
          ),
        ),
      ),
      home: const ShadowHomePage(),
    );
  }
}

class ChatMessage {
  const ChatMessage({required this.text, required this.isUser});

  final String text;
  final bool isUser;
}

class ShadowHomePage extends StatefulWidget {
  const ShadowHomePage({super.key});

  @override
  State<ShadowHomePage> createState() => _ShadowHomePageState();
}

class _ShadowHomePageState extends State<ShadowHomePage> {
  final TextEditingController _messageController = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  final List<ChatMessage> _messages = [];

  @override
  void dispose() {
    _messageController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  void _sendMessage() {
    final text = _messageController.text.trim();
    if (text.isEmpty) return;

    setState(() {
      _messages.add(ChatMessage(text: text, isUser: true));
      _messageController.clear();
    });

    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 250),
          curve: Curves.easeOut,
        );
      }
    });

    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text(
          'Message added. Connect the SHADOW backend to enable AI replies.',
        ),
        behavior: SnackBarBehavior.floating,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isWide = MediaQuery.sizeOf(context).width >= 760;

    return Scaffold(
      appBar: AppBar(
        titleSpacing: 20,
        title: const Row(
          children: [
            _ShadowMark(size: 32),
            SizedBox(width: 11),
            Text(
              'SHADOW',
              style: TextStyle(
                fontWeight: FontWeight.w800,
                letterSpacing: 2.2,
              ),
            ),
          ],
        ),
        actions: [
          const _ConnectionStatus(),
          const SizedBox(width: 14),
          IconButton(
            tooltip: 'Settings (coming soon)',
            onPressed: () => _showNotConnected(context),
            icon: const Icon(Icons.tune_rounded),
          ),
          const SizedBox(width: 8),
        ],
      ),
      body: SafeArea(
        child: Row(
          children: [
            if (isWide) const _SidePanel(),
            Expanded(
              child: Column(
                children: [
                  const _BackendNotice(),
                  Expanded(
                    child: _messages.isEmpty
                        ? const _WelcomePanel()
                        : ListView.builder(
                            controller: _scrollController,
                            padding: const EdgeInsets.fromLTRB(20, 24, 20, 20),
                            itemCount: _messages.length,
                            itemBuilder: (context, index) {
                              final message = _messages[index];
                              return _MessageBubble(message: message);
                            },
                          ),
                  ),
                  _Composer(
                    controller: _messageController,
                    onSend: _sendMessage,
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
      drawer: isWide ? null : const Drawer(child: _SidePanel()),
    );
  }

  void _showNotConnected(BuildContext context) {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text('This feature will be implemented in a later step.'),
        behavior: SnackBarBehavior.floating,
      ),
    );
  }
}

class _ShadowMark extends StatelessWidget {
  const _ShadowMark({this.size = 40});

  final double size;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(size * 0.32),
        gradient: const LinearGradient(
          colors: [Color(0xFF9B8CFF), Color(0xFF4F46B8)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        boxShadow: const [
          BoxShadow(
            color: Color(0x338B7CFF),
            blurRadius: 18,
            spreadRadius: 1,
          ),
        ],
      ),
      child: Icon(
        Icons.auto_awesome_rounded,
        color: Colors.white,
        size: size * 0.58,
      ),
    );
  }
}

class _ConnectionStatus extends StatelessWidget {
  const _ConnectionStatus();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 7),
      decoration: BoxDecoration(
        color: const Color(0xFF2A2418),
        borderRadius: BorderRadius.circular(30),
        border: Border.all(color: const Color(0xFF5B4726)),
      ),
      child: const Row(
        children: [
          Icon(Icons.circle, color: Color(0xFFFFC56B), size: 8),
          SizedBox(width: 7),
          Text(
            'NOT CONNECTED',
            style: TextStyle(
              color: Color(0xFFFFD79A),
              fontSize: 10,
              fontWeight: FontWeight.w700,
              letterSpacing: 0.7,
            ),
          ),
        ],
      ),
    );
  }
}

class _BackendNotice extends StatelessWidget {
  const _BackendNotice();

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      margin: const EdgeInsets.fromLTRB(18, 10, 18, 0),
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 11),
      decoration: BoxDecoration(
        color: const Color(0xFF171A27),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFF30334A)),
      ),
      child: const Row(
        children: [
          Icon(Icons.info_outline_rounded, color: Color(0xFFB5AFFF), size: 18),
          SizedBox(width: 10),
          Expanded(
            child: Text(
              'App foundation ready. AI services are not connected yet.',
              style: TextStyle(color: Color(0xFFC5C8D5), fontSize: 12),
            ),
          ),
        ],
      ),
    );
  }
}

class _WelcomePanel extends StatelessWidget {
  const _WelcomePanel();

  @override
  Widget build(BuildContext context) {
    return Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(28),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 520),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const _ShadowMark(size: 76),
              const SizedBox(height: 25),
              const Text(
                'Your companion is taking shape.',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontSize: 25,
                  fontWeight: FontWeight.w700,
                ),
              ),
              const SizedBox(height: 10),
              const Text(
                'SHADOW will bring conversation, voice, memory, and a customisable anime companion together in one place.',
                textAlign: TextAlign.center,
                style: TextStyle(
                  color: Color(0xFF9AA1B3),
                  height: 1.6,
                  fontSize: 14,
                ),
              ),
              const SizedBox(height: 26),
              const Wrap(
                alignment: WrapAlignment.center,
                spacing: 9,
                runSpacing: 9,
                children: [
                  _FeatureChip(icon: Icons.chat_bubble_outline, label: 'AI Chat'),
                  _FeatureChip(icon: Icons.graphic_eq, label: 'Voice'),
                  _FeatureChip(icon: Icons.face_retouching_natural, label: 'Companion'),
                  _FeatureChip(icon: Icons.memory, label: 'Memory'),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _FeatureChip extends StatelessWidget {
  const _FeatureChip({required this.icon, required this.label});

  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
      decoration: BoxDecoration(
        color: const Color(0xFF151A27),
        borderRadius: BorderRadius.circular(30),
        border: Border.all(color: const Color(0xFF2B3142)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 15, color: const Color(0xFFB5AFFF)),
          const SizedBox(width: 7),
          Text(label, style: const TextStyle(fontSize: 12)),
        ],
      ),
    );
  }
}

class _MessageBubble extends StatelessWidget {
  const _MessageBubble({required this.message});

  final ChatMessage message;

  @override
  Widget build(BuildContext context) {
    final alignment =
        message.isUser ? CrossAxisAlignment.end : CrossAxisAlignment.start;
    final color = message.isUser
        ? const Color(0xFF5146A8)
        : const Color(0xFF171C2A);

    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: Column(
        crossAxisAlignment: alignment,
        children: [
          Text(
            message.isUser ? 'YOU' : 'SHADOW',
            style: const TextStyle(
              color: Color(0xFF858DA1),
              fontSize: 10,
              fontWeight: FontWeight.w700,
              letterSpacing: 1,
            ),
          ),
          const SizedBox(height: 6),
          ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 620),
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 15, vertical: 12),
              decoration: BoxDecoration(
                color: color,
                borderRadius: BorderRadius.circular(16),
                border: Border.all(color: const Color(0xFF343A50)),
              ),
              child: Text(
                message.text,
                style: const TextStyle(height: 1.45, fontSize: 14),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _Composer extends StatelessWidget {
  const _Composer({required this.controller, required this.onSend});

  final TextEditingController controller;
  final VoidCallback onSend;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.fromLTRB(18, 12, 18, 18),
      decoration: const BoxDecoration(
        border: Border(top: BorderSide(color: Color(0xFF202637))),
      ),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 820),
          child: Row(
            children: [
              Expanded(
                child: TextField(
                  controller: controller,
                  minLines: 1,
                  maxLines: 5,
                  textInputAction: TextInputAction.send,
                  onSubmitted: (_) => onSend(),
                  decoration: const InputDecoration(
                    hintText: 'Write a message to SHADOW...',
                    contentPadding:
                        EdgeInsets.symmetric(horizontal: 17, vertical: 14),
                  ),
                ),
              ),
              const SizedBox(width: 10),
              SizedBox(
                height: 52,
                width: 52,
                child: FilledButton(
                  onPressed: onSend,
                  style: FilledButton.styleFrom(
                    padding: EdgeInsets.zero,
                    backgroundColor: const Color(0xFF7465E8),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                    ),
                  ),
                  child: const Icon(Icons.arrow_upward_rounded),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _SidePanel extends StatelessWidget {
  const _SidePanel();

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 245,
      padding: const EdgeInsets.all(18),
      decoration: const BoxDecoration(
        color: Color(0xFF0D111B),
        border: Border(right: BorderSide(color: Color(0xFF202637))),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'WORKSPACE',
            style: TextStyle(
              color: Color(0xFF858DA1),
              fontSize: 10,
              fontWeight: FontWeight.w700,
              letterSpacing: 1.4,
            ),
          ),
          const SizedBox(height: 15),
          const _NavItem(
            icon: Icons.chat_bubble_outline_rounded,
            label: 'New conversation',
            selected: true,
          ),
          const _NavItem(icon: Icons.history_rounded, label: 'History'),
          const _NavItem(icon: Icons.bookmark_border_rounded, label: 'Memory'),
          const _NavItem(icon: Icons.checklist_rounded, label: 'Tasks'),
          const _NavItem(icon: Icons.folder_open_rounded, label: 'Documents'),
          const Spacer(),
          const Divider(color: Color(0xFF252B3A)),
          const _NavItem(icon: Icons.settings_outlined, label: 'Settings'),
          const SizedBox(height: 8),
          const Text(
            'SHADOW v1.0 • FOUNDATION',
            style: TextStyle(color: Color(0xFF737B8E), fontSize: 9),
          ),
        ],
      ),
    );
  }
}

class _NavItem extends StatelessWidget {
  const _NavItem({
    required this.icon,
    required this.label,
    this.selected = false,
  });

  final IconData icon;
  final String label;
  final bool selected;

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(bottom: 5),
      decoration: BoxDecoration(
        color: selected ? const Color(0xFF24213E) : Colors.transparent,
        borderRadius: BorderRadius.circular(11),
      ),
      child: ListTile(
        dense: true,
        leading: Icon(
          icon,
          size: 19,
          color: selected ? const Color(0xFFB5AFFF) : const Color(0xFF9299AA),
        ),
        title: Text(
          label,
          style: TextStyle(
            fontSize: 13,
            color: selected ? Colors.white : const Color(0xFFB4BAC8),
            fontWeight: selected ? FontWeight.w600 : FontWeight.w400,
          ),
        ),
        onTap: () {},
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(11)),
      ),
    );
  }
}
