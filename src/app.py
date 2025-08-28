#!/usr/bin/env python3
"""
TestMonkey Web Application
Flask-based web interface for natural language browser testing
"""

import asyncio
import threading
import os
from flask import Flask, render_template, request, jsonify, send_file
from dotenv import load_dotenv

from core.claude_computer_use import ClaudeComputerUse

# Load environment variables
load_dotenv()

app = Flask(__name__, 
           template_folder='web/templates',
           static_folder='web/static')

class TestMonkeyWeb:
    """Web interface for TestMonkey"""
    
    def __init__(self):
        self.claude_computer = None
        self.is_running = False
        self.test_logs = []
        
    def log_result(self, message: str):
        """Add message to logs"""
        self.test_logs.append(message)
        print(message)  # Also print to console
        
    def clear_logs(self):
        """Clear test logs"""
        self.test_logs = []
        
    async def run_test(self, test_description: str, display_mode: str = "real", **display_kwargs) -> bool:
        """Run a test with Claude computer use"""
        self.claude_computer = ClaudeComputerUse(
            log_callback=self.log_result,
            display_mode=display_mode,
            **display_kwargs
        )
        
        # Open browser first (if using real display)
        if display_mode == "real":
            self.claude_computer.open_browser()
        
        # Run the test
        return await self.claude_computer.run_test(test_description)

# Global test monkey instance
test_monkey = TestMonkeyWeb()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/history-page')
def history_page():
    """Test history page"""
    return render_template('history.html')

@app.route('/run_test', methods=['POST'])
def run_test():
    """Run a test"""
    if test_monkey.is_running:
        return jsonify({'error': 'Test already running'}), 400
        
    data = request.get_json()
    test_description = data.get('test_description', '').strip()
    display_mode = data.get('display_mode', 'real')
    display_width = data.get('display_width', 1920)
    display_height = data.get('display_height', 1080)
    
    if not test_description:
        return jsonify({'error': 'Please enter a test description'}), 400
    
    # Clear previous logs
    test_monkey.clear_logs()
    test_monkey.is_running = True
    
    # Run test in background thread
    def run_async_test():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Prepare display kwargs for virtual mode
            display_kwargs = {}
            if display_mode == "virtual":
                display_kwargs.update({
                    'width': display_width,
                    'height': display_height,
                    'display_num': 99
                })
            
            loop.run_until_complete(test_monkey.run_test(
                test_description, 
                display_mode=display_mode,
                **display_kwargs
            ))
        finally:
            test_monkey.is_running = False
    
    thread = threading.Thread(target=run_async_test)
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': f'Test started in {display_mode} mode'})

@app.route('/stop_test', methods=['POST'])
def stop_test():
    """Stop running test"""
    test_monkey.is_running = False
    test_monkey.log_result("🛑 Test stopped by user")
    return jsonify({'message': 'Test stopped'})

@app.route('/logs')
def get_logs():
    """Get current test logs"""
    return jsonify({
        'logs': test_monkey.test_logs,
        'is_running': test_monkey.is_running
    })

@app.route('/status')
def get_status():
    """Get current status"""
    api_key = os.getenv('ANTHROPIC_API_KEY')
    return jsonify({
        'is_running': test_monkey.is_running,
        'has_api_key': bool(api_key),
        'log_count': len(test_monkey.test_logs)
    })

@app.route('/history')
def get_test_history():
    """Get test history"""
    if test_monkey.claude_computer:
        history = test_monkey.claude_computer.get_test_history()
        return jsonify({'tests': history})
    return jsonify({'tests': []})

@app.route('/history/<test_id>')
def get_test_details(test_id):
    """Get detailed test information"""
    if test_monkey.claude_computer:
        test_details = test_monkey.claude_computer.get_test_details(test_id)
        if test_details:
            return jsonify(test_details)
    return jsonify({'error': 'Test not found'}), 404

@app.route('/stats')
def get_test_stats():
    """Get test statistics"""
    if test_monkey.claude_computer:
        stats = test_monkey.claude_computer.get_test_stats()
        return jsonify(stats)
    return jsonify({
        'total_tests': 0,
        'status_counts': {},
        'avg_duration_seconds': 0,
        'recent_tests': 0
    })

@app.route('/video/<filename>')
def serve_video(filename):
    """Serve video files"""
    try:
        video_path = os.path.join('recordings', filename)
        if os.path.exists(video_path):
            return send_file(video_path, mimetype='video/mp4')
        return jsonify({'error': 'Video not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🐒 TestMonkey Web MVP starting...")
    print("💡 Make sure you have a .env file with ANTHROPIC_API_KEY")
    print("💡 Get your API key from: https://console.anthropic.com/")
    print("🌐 Open http://localhost:5000 in your browser")
    
    app.run(debug=True, host='127.0.0.1', port=5000)
