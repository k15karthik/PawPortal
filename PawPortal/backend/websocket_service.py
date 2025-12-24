"""
WebSocket Client for Real-time Updates in PawPortal
Provides live notifications, messages, and alerts
"""
import threading
import json
from typing import Callable, Optional, Dict, Any
from kivy.clock import Clock


class WebSocketClient:
    """
    WebSocket client for real-time updates
    Note: For production use, install websocket-client: pip install websocket-client
    For now, we'll use polling as a fallback
    """
    
    def __init__(self, api_client, app):
        """
        Initialize WebSocket client
        
        Args:
            api_client: APIClient instance for HTTP fallback
            app: Main app instance
        """
        self.api_client = api_client
        self.app = app
        self.connected = False
        self.ws = None
        self.thread = None
        
        # Callbacks for different event types
        self.callbacks = {
            'message': [],
            'notification': [],
            'alert': [],
            'update': []
        }
        
        # Polling as fallback (if WebSocket not available)
        self.polling_interval = 5.0  # seconds
        self.polling_event = None
        
        # Try to import websocket, fall back to polling if not available
        try:
            import websocket
            self.has_websocket = True
            print("WebSocket support available")
        except ImportError:
            self.has_websocket = False
            print("WebSocket not available, using polling fallback")
    
    def connect(self, ws_url: str = None):
        """
        Connect to WebSocket server or start polling
        
        Args:
            ws_url: WebSocket URL (e.g., ws://34.225.66.230/ws)
        """
        if self.has_websocket and ws_url:
            self._connect_websocket(ws_url)
        else:
            self._start_polling()
    
    def _connect_websocket(self, ws_url: str):
        """Connect to WebSocket server (requires websocket-client)"""
        import websocket
        
        def on_message(ws, message):
            """Handle incoming WebSocket message"""
            try:
                data = json.loads(message)
                event_type = data.get('type', 'update')
                
                # Trigger callbacks on main thread
                Clock.schedule_once(
                    lambda dt: self._trigger_callbacks(event_type, data),
                    0
                )
            except json.JSONDecodeError:
                print(f"Invalid JSON message: {message}")
        
        def on_error(ws, error):
            """Handle WebSocket error"""
            print(f"WebSocket error: {error}")
            self.connected = False
        
        def on_close(ws, close_status_code, close_msg):
            """Handle WebSocket close"""
            print("WebSocket connection closed")
            self.connected = False
            # Attempt reconnect after 5 seconds
            Clock.schedule_once(lambda dt: self.connect(ws_url), 5.0)
        
        def on_open(ws):
            """Handle WebSocket open"""
            print("WebSocket connected")
            self.connected = True
            
            # Send authentication
            if self.api_client and self.api_client.token:
                ws.send(json.dumps({
                    'type': 'auth',
                    'token': self.api_client.token
                }))
        
        # Create WebSocket connection
        self.ws = websocket.WebSocketApp(
            ws_url,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close,
            on_open=on_open
        )
        
        # Run in separate thread
        self.thread = threading.Thread(target=self.ws.run_forever, daemon=True)
        self.thread.start()
    
    def _start_polling(self):
        """Start HTTP polling as fallback"""
        print("Starting HTTP polling for updates")
        self.connected = True
        
        # Poll for notifications and messages
        self.polling_event = Clock.schedule_interval(
            lambda dt: self._poll_updates(),
            self.polling_interval
        )
    
    def _poll_updates(self):
        """Poll for updates via HTTP"""
        if not self.api_client:
            return
        
        try:
            # Poll for new notifications
            notifications = self.api_client.get_notifications(unread_only=True, limit=5)
            # Check for None (error) vs empty list (no notifications)
            if notifications is not None:
                for notif in notifications:
                    self._trigger_callbacks('notification', notif)
        except Exception as e:
            print(f"Error polling updates: {e}")
    
    def disconnect(self):
        """Disconnect WebSocket or stop polling"""
        self.connected = False
        
        if self.ws:
            self.ws.close()
            self.ws = None
        
        if self.polling_event:
            self.polling_event.cancel()
            self.polling_event = None
        
        print("Disconnected from real-time updates")
    
    def on(self, event_type: str, callback: Callable):
        """
        Register callback for event type
        
        Args:
            event_type: Type of event ('message', 'notification', 'alert', 'update')
            callback: Function to call when event occurs
        """
        if event_type in self.callbacks:
            self.callbacks[event_type].append(callback)
    
    def off(self, event_type: str, callback: Callable):
        """Remove callback for event type"""
        if event_type in self.callbacks and callback in self.callbacks[event_type]:
            self.callbacks[event_type].remove(callback)
    
    def _trigger_callbacks(self, event_type: str, data: Dict[str, Any]):
        """Trigger all callbacks for an event type"""
        if event_type in self.callbacks:
            for callback in self.callbacks[event_type]:
                try:
                    callback(data)
                except Exception as e:
                    print(f"Error in callback for {event_type}: {e}")
    
    def send(self, event_type: str, data: Dict[str, Any]):
        """
        Send event to server
        
        Args:
            event_type: Type of event to send
            data: Event data
        """
        message = {
            'type': event_type,
            **data
        }
        
        if self.ws and self.connected:
            try:
                self.ws.send(json.dumps(message))
            except Exception as e:
                print(f"Error sending WebSocket message: {e}")


def create_websocket_client(api_client, app, ws_url: str = None) -> WebSocketClient:
    """
    Create and connect WebSocket client
    
    Args:
        api_client: APIClient instance
        app: Main app instance
        ws_url: WebSocket URL (optional)
        
    Returns:
        Connected WebSocketClient instance
    """
    client = WebSocketClient(api_client, app)
    
    # Auto-detect WebSocket URL from API base
    if not ws_url and api_client and api_client.base_url:
        ws_url = api_client.base_url.replace('http://', 'ws://').replace('https://', 'wss://') + '/ws'
    
    if ws_url:
        client.connect(ws_url)
    else:
        client._start_polling()
    
    return client

