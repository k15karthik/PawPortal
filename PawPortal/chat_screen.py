from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDFlatButton, MDRaisedButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.scrollview import MDScrollView
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle, Ellipse
from kivy.clock import Clock
from fonts import FONT_NAME
from theme import Colors, Typography, Spacing

from chatbot_backend import ChatBot
from backend.ai_chatbot_service import create_ai_chatbot
from backend.websocket_service import create_websocket_client

class MessageBubble(MDBoxLayout):
    def __init__(self, text, is_user=True, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.padding = [dp(5), dp(2)]
        self.spacing = dp(8)
        
        # Create avatar container
        avatar_container = MDBoxLayout(
            size_hint=(None, None), 
            size=(dp(30), dp(30))
        )
        
        # Create message bubble container
        bubble_container = MDBoxLayout(
            size_hint=(None, None),
            padding=[dp(14), dp(10)]
        )
        
        # Message label with proper wrapping
        max_bubble_width = dp(450)
        
        message_label = MDLabel(
            text=text,
            theme_text_color="Custom",
            text_color=Colors.DARKEST_GRAY if is_user else Colors.WHITE,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            halign='left',
            size_hint=(None, None),
            width=max_bubble_width - dp(24),
            padding=[dp(8), dp(6)]
        )
        
        # Calculate height based on text
        message_label.text_size = (message_label.width, None)
        message_label.texture_update()
        message_label.height = max(message_label.texture_size[1] + dp(12), dp(35))
        
        bubble_container.add_widget(message_label)
        
        # Set bubble size
        bubble_container.width = max_bubble_width
        bubble_container.height = message_label.height + dp(16)
        
        # Update this widget's height
        self.height = bubble_container.height + dp(10)
        
        # Store references
        self.bubble_container = bubble_container
        self.avatar_container = avatar_container
        
        # Draw avatar circle with color palette
        with avatar_container.canvas:
            if is_user:
                Color(*Colors.LIGHT_GREEN)
            else:
                Color(*Colors.DARK_GREEN)
            self.avatar_circle = Ellipse(
                pos=avatar_container.pos,
                size=avatar_container.size
            )

        # Draw message bubble with color palette - more rounded like the reference
        with bubble_container.canvas.before:
            if is_user:
                Color(*Colors.LIGHT_GREEN)
            else:
                Color(*Colors.MEDIUM_GRAY)
            self.bubble_rect = RoundedRectangle(
                pos=bubble_container.pos,
                size=bubble_container.size,
                radius=[dp(20), dp(20), dp(20), dp(20)]
            )
        
        # Bind updates for canvas elements
        avatar_container.bind(pos=self._update_avatar, size=self._update_avatar)
        bubble_container.bind(pos=self._update_bubble, size=self._update_bubble)
        
        # Layout based on user/other - avatar on right for user, left for staff
        if is_user:
            spacer = MDBoxLayout(size_hint_x=1)
            self.add_widget(spacer)
            self.add_widget(bubble_container)
            self.add_widget(avatar_container)
        else:
            self.add_widget(avatar_container)
            self.add_widget(bubble_container)
            spacer = MDBoxLayout(size_hint_x=1)
            self.add_widget(spacer)
    
    def _update_bubble(self, instance, value):
        self.bubble_rect.pos = instance.pos
        self.bubble_rect.size = instance.size
    
    def _update_avatar(self, instance, value):
        self.avatar_circle.pos = instance.pos
        self.avatar_circle.size = instance.size


class ChatScreen(MDScreen):
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.message_count = 0
        self.api_client = None
        
        # Initialize both rule-based and AI bots
        api_client = None
        if app and hasattr(app, 'api_client') and app.api_client:
            api_client = app.api_client
        
        self.bot = ChatBot(api_client=api_client)  # Rule-based fallback
        self.ai_bot = create_ai_chatbot(api_client=api_client)  # AI-powered bot
        self.use_ai_bot = True  # Prefer AI bot when available

        # Selected person for conversations
        self.selected_person = None
        self.selected_role = None
        self.selected_user_id = None
        self.conversation_messages = []
        
        # Real-time updates
        self.polling_event = None
        self.ws_client = None

        # Set background using theme
        self.md_bg_color = Colors.DARKEST_GRAY

        # Main vertical layout
        main_layout = MDBoxLayout(orientation='vertical')

        # ==================== HEADER ====================
        header = MDBoxLayout(
            size_hint_y=None,
            height=Spacing.TOOLBAR_HEIGHT,
            padding=[Spacing.SPACING_LARGE, dp(0)],
            spacing=Spacing.SPACING_LARGE,
            md_bg_color=Colors.DARK_GRAY
        )
        
        # Back button with bubble
        back_btn_container = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(100), dp(45)),
            padding=[dp(5), dp(5)],
            pos_hint={'center_y': 0.5}
        )
        
        with back_btn_container.canvas.before:
            Color(*Colors.LIGHT_GREEN)
            back_bubble = RoundedRectangle(
                pos=back_btn_container.pos,
                size=back_btn_container.size,
                radius=[dp(22)]
            )

        def update_back_bubble(instance, value):
            back_bubble.pos = instance.pos
            back_bubble.size = instance.size

        back_btn_container.bind(
            pos=update_back_bubble,
            size=update_back_bubble
        )

        back_btn = MDFlatButton(
            text='< BACK',
            font_size=Typography.BODY_MEDIUM,
            font_name=Typography.FONT_NAME,
            theme_text_color="Custom",
            text_color=Colors.DARKEST_GRAY,
            size_hint=(1, 1),
            on_release=self.go_back
        )
        back_btn_container.add_widget(back_btn)
        
        # Avatar circle
        avatar = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(35), dp(35)),
            pos_hint={'center_y': 0.5}
        )
        with avatar.canvas.before:
            Color(*Colors.DARK_GREEN)
            avatar_ellipse = Ellipse(pos=avatar.pos, size=avatar.size)
        avatar.bind(pos=lambda i, v: setattr(avatar_ellipse, 'pos', v))
        avatar.bind(size=lambda i, v: setattr(avatar_ellipse, 'size', v))

        # Contact name with custom font
        self.contact_name = MDLabel(
            text='Select a conversation',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='left',
            size_hint_x=1
        )
        self.mode = "staff"

        self.mode_button = MDRaisedButton(
            text="BOT CHAT",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.DARKEST_GRAY,
            md_bg_color=Colors.LIGHT_GREEN,
            elevation=2,
            size_hint=(None, None),
            size=('120dp', '40dp'),
            on_release=self.toggle_mode
        )
        self.mode_active = True  # Track if bot mode is active

        # Delete conversation button
        self.delete_btn = MDIconButton(
            icon="trash-can",
            icon_size="24sp",
            theme_text_color="Custom",
            icon_color=Colors.LIGHT_GREEN,
            size_hint=(None, None),
            size=(dp(40), dp(40)),
            pos_hint={'center_y': 0.5},
            on_release=self._on_delete_from_chat
        )

        # Add header elements
        header.add_widget(back_btn_container)
        header.add_widget(avatar)
        header.add_widget(self.contact_name)
        header.add_widget(self.mode_button)
        header.add_widget(Widget(size_hint_x=1))  # Spacer
        header.add_widget(self.delete_btn)
        
        # ==================== MESSAGES AREA ====================
        self.scroll = MDScrollView(do_scroll_x=False)
        
        self.messages_container = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_MEDIUM],
            spacing=dp(8)
        )
        self.messages_container.bind(minimum_height=self.messages_container.setter('height'))
        
        self.scroll.add_widget(self.messages_container)
        
        # ==================== INPUT AREA ====================
        input_area = MDBoxLayout(
            size_hint_y=None,
            height=dp(80),
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_SMALL],
            spacing=Spacing.SPACING_MEDIUM,
            md_bg_color=Colors.DARK_GRAY
        )
        
        # Text input
        self.message_input = MDTextField(
            hint_text='Type a message...',
            size_hint_x=1,
            size_hint_y=None,
            height=dp(50),
            multiline=False,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN
        )
        self.message_input.bind(on_text_validate=lambda x: self.send_message())
        
        # Send button
        send_btn = MDRaisedButton(
            text='SEND',
            font_size=Typography.BODY_MEDIUM,
            font_name=Typography.FONT_NAME,
            size_hint=(None, None),
            size=(dp(120), dp(50)),
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            on_release=lambda x: self.send_message()
        )
        
        # Add input area elements
        input_area.add_widget(self.message_input)
        input_area.add_widget(send_btn)
        
        # ==================== ASSEMBLE LAYOUT ====================
        main_layout.add_widget(header)
        main_layout.add_widget(self.scroll)
        main_layout.add_widget(input_area)
        
        self.add_widget(main_layout)

    def send_message(self):
        """Add the user's message to the chat view."""
        text = self.message_input.text.strip()
        if not text:
            return

        # Add user message bubble
        self.messages_container.add_widget(MessageBubble(text=text, is_user=True))
        
        # Simulate a response (replace with your actual logic)
        if self.mode == "bot":
            Clock.schedule_once(lambda dt: self._bot_respond(text), 0.6)
        
        else:
            Clock.schedule_once(
                lambda dt: self.messages_container.add_widget(
                    MessageBubble(text="Thanks for your message! A staff member will respond soon.", is_user=False)
                ),
                0.5
            )
        
        self.message_count += 1

        # Clear input field
        self.message_input.text = ""
        
        # Scroll to bottom
        Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 0), 0.1)

    def update_chat_header(self):
        """Update header with selected person's name and load messages from API"""
        if self.selected_person:
            self.contact_name.text = self.selected_person
            self.messages_container.clear_widgets()

            # Initialize API client if not already done
            if not self.api_client and self.app:
                from api_client import create_api_client
                try:
                    self.api_client = create_api_client(self.app)
                    
                    # Initialize WebSocket client for real-time updates
                    if not self.ws_client:
                        self.ws_client = create_websocket_client(self.api_client, self.app)
                        # Register callback for new messages
                        self.ws_client.on('message', self._on_websocket_message)
                        self.ws_client.on('notification', self._on_websocket_notification)
                except Exception as e:
                    print(f"Could not create API client: {e}")

            # Load existing messages from API
            self.load_messages_from_api()
            
            # Start polling for new messages
            self.start_message_polling()

            # Add a greeting if no messages loaded
            if self.messages_container.children == []:
                greeting = f"Chat with {self.selected_person} ({self.selected_role})"
                self.messages_container.add_widget(
                    MessageBubble(text=greeting, is_user=False)
                )

            # Load saved messages if they exist
            if hasattr(self, 'conversation_messages') and self.conversation_messages:
                for msg in self.conversation_messages:
                    is_user = msg.get('sender') == 'user'
                    self.messages_container.add_widget(
                        MessageBubble(
                            text=msg.get('text', ''),
                            is_user=is_user
                        )
                    )

    def go_back(self, instance):
        """Navigate back to conversations list"""
        if self.app:
            self.app.go('conversations')

    def _on_delete_from_chat(self, instance):
        """Handle delete conversation from chat screen"""
        from kivymd.uix.dialog import MDDialog

        # Get the conversations screen to access its delete functionality
        if not self.app or not hasattr(self.app, 'conversations_screen'):
            return

        conversations_screen = self.app.conversations_screen
        user_id = self.selected_user_id
        contact_name = self.selected_person

        if not user_id or not contact_name:
            return

        # Create confirmation dialog
        dialog_content = MDBoxLayout(
            orientation='vertical',
            spacing=dp(15),
            padding=dp(20),
            md_bg_color=Colors.DARK_GRAY,
            size_hint_y=None,
            height=dp(150)
        )

        # Confirmation text
        confirm_label = Label(
            text=f"Delete conversation with {contact_name}?",
            color=Colors.WHITE,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(60)
        )
        confirm_label.bind(size=confirm_label.setter('text_size'))

        warning_label = Label(
            text="This action cannot be undone.",
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(40)
        )
        warning_label.bind(size=warning_label.setter('text_size'))

        dialog_content.add_widget(confirm_label)
        dialog_content.add_widget(warning_label)

        # Create buttons
        cancel_btn = MDFlatButton(
            text="Cancel",
            font_name=Typography.FONT_NAME,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN
        )
        delete_btn = MDRaisedButton(
            text="Delete",
            font_name=Typography.FONT_NAME,
            md_bg_color=(1, 0.3, 0.3, 1),  # Red color for delete
            text_color=Colors.WHITE
        )

        # Create dialog
        dialog = MDDialog(
            title='Delete Conversation',
            type='custom',
            content_cls=dialog_content,
            size_hint=(0.85, 0.5),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            buttons=[cancel_btn, delete_btn],
            md_bg_color=Colors.DARK_GRAY
        )

        # Bind buttons
        cancel_btn.bind(on_release=dialog.dismiss)
        delete_btn.bind(on_release=lambda btn: self._confirm_delete_from_chat(dialog, conversations_screen, user_id))

        dialog.open()

    def _confirm_delete_from_chat(self, dialog, conversations_screen, user_id):
        """Confirm delete from chat and return to conversations list"""
        # Use conversations screen's delete method
        if user_id in conversations_screen.saved_conversations:
            del conversations_screen.saved_conversations[user_id]

        # Save changes
        conversations_screen.save_conversations()

        # Close dialog
        dialog.dismiss()

        # Go back to conversations list
        self.go_back(None)

        # Refresh conversations display when we return
        conversations_screen.refresh_conversations_display()

    def toggle_mode(self, instance):
        """Toggle between staff and chatbot mode"""
        if self.mode == "staff":
            self.mode = "bot"
            self.mode_button.text = "STAFF CHAT"
            self.mode_button.md_bg_color = Colors.LIGHT_GREEN
            self.mode_button.text_color = Colors.DARKEST_GRAY
            self.messages_container.add_widget(
                MessageBubble(
                    text = "Bot mode activated! I'll handle your messages now!",
                    is_user = False
                )
            )
        else:
            self.mode = "staff"
            self.mode_button.text = "BOT CHAT"
            self.mode_button.md_bg_color = Colors.DARK_GREEN
            self.mode_button.text_color = Colors.WHITE
            self.messages_container.add_widget(
                MessageBubble(
                    text = "Switched back to staff chat. Messages will go directly to staff now.",
                    is_user = False
                )
            )
        Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 0), 0.1)
    
    def load_messages_from_api(self):
        """Load messages from API for the selected conversation"""
        if not self.api_client or not self.selected_user_id:
            return
        
        try:
            messages = self.api_client.get_messages(limit=50)
            # Check for None (error) vs empty list (no messages)
            if messages is not None:
                # Filter messages for this conversation
                current_user_id = getattr(self.app, 'user_id', None)
                conversation_messages = [
                    msg for msg in messages
                    if (msg.get('sender_id') == self.selected_user_id and msg.get('recipient_id') == current_user_id) or
                       (msg.get('sender_id') == current_user_id and msg.get('recipient_id') == self.selected_user_id)
                ]
                
                # Display messages
                for msg in reversed(conversation_messages):  # Oldest first
                    is_user = msg.get('sender_id') == current_user_id
                    self.messages_container.add_widget(
                        MessageBubble(
                            text=msg.get('message_body', ''),
                            is_user=is_user
                        )
                    )
                
                if conversation_messages:
                    print(f"Loaded {len(conversation_messages)} messages from API")
        except Exception as e:
            print(f"Error loading messages from API: {e}")
    
    def start_message_polling(self):
        """Start polling for new messages every 5 seconds"""
        # Stop any existing polling
        self.stop_message_polling()
        
        # Start new polling
        if self.api_client and self.selected_user_id:
            self.polling_event = Clock.schedule_interval(
                lambda dt: self.poll_for_new_messages(),
                5.0  # Poll every 5 seconds
            )
            print("Started message polling")
    
    def stop_message_polling(self):
        """Stop polling for messages"""
        if self.polling_event:
            self.polling_event.cancel()
            self.polling_event = None
            print("Stopped message polling")
    
    def poll_for_new_messages(self):
        """Check for new messages from API"""
        if not self.api_client or not self.selected_user_id:
            return
        
        try:
            messages = self.api_client.get_messages(limit=10)
            # Check for None (error) vs empty list (no new messages)
            if messages is not None:
                # Get current user ID
                current_user_id = getattr(self.app, 'user_id', None)
                
                # Check for new unread messages
                for msg in messages:
                    if (msg.get('sender_id') == self.selected_user_id and 
                        msg.get('recipient_id') == current_user_id and
                        not msg.get('is_read')):
                        
                        # Add new message to chat
                        self.messages_container.add_widget(
                            MessageBubble(
                                text=msg.get('message_body', ''),
                                is_user=False
                            )
                        )
                        
                        # Mark as read
                        self.api_client.mark_message_read(msg.get('message_id'))
                        
                        # Scroll to bottom
                        Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 0), 0.1)
        except Exception as e:
            print(f"Error polling messages: {e}")
    
    def on_leave(self):
        """Called when leaving the screen"""
        self.stop_message_polling()
    
    def _on_websocket_message(self, data: dict):
        """Handle incoming WebSocket message"""
        # Check if message is for current conversation
        if (data.get('sender_id') == self.selected_user_id or 
            data.get('recipient_id') == self.selected_user_id):
            
            # Add message to chat
            current_user_id = getattr(self.app, 'user_id', None)
            is_user = data.get('sender_id') == current_user_id
            
            self.messages_container.add_widget(
                MessageBubble(
                    text=data.get('message_body', data.get('text', '')),
                    is_user=is_user
                )
            )
            
            # Scroll to bottom
            Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 0), 0.1)
            
            # Mark as read if it's not from us
            if not is_user and self.api_client:
                message_id = data.get('message_id')
                if message_id:
                    self.api_client.mark_message_read(message_id)
    
    def _on_websocket_notification(self, data: dict):
        """Handle incoming WebSocket notification"""
        print(f"Received notification: {data.get('title', 'New notification')}")
        # Could show a toast or update UI badge
    
    def _bot_respond(self, user_text):
        """Helper function to add a bot reply to the chat"""
        # Use AI bot if available, otherwise fallback to rule-based
        if self.use_ai_bot and self.ai_bot.has_openai:
            reply = self.ai_bot.get_reply(user_text)
        else:
            reply = self.bot.get_reply(user_text)
        
        self.messages_container.add_widget(
            MessageBubble(
                text = reply,
                is_user = False
            )
        )
        Clock.schedule_once(lambda dt : setattr(self.scroll, 'scroll_y', 0), 0.1)


class ConversationsListScreen(MDScreen):
    """Screen showing list of saved conversations with staff members"""

    def __init__(self, app=None, chat_screen=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.chat_screen = chat_screen
        self.all_staff_members = []  # Store all staff for searching
        self.saved_conversations = {}  # Store saved conversations: {user_id: {name, role, messages}}

        # Set background
        self.md_bg_color = Colors.DARKEST_GRAY

        # Main layout
        self.main_layout = MDBoxLayout(orientation='vertical')

        # Header
        header = MDBoxLayout(
            size_hint_y=None,
            height=Spacing.TOOLBAR_HEIGHT,
            padding=[Spacing.SPACING_LARGE, dp(0)],
            spacing=Spacing.SPACING_LARGE,
            md_bg_color=Colors.DARK_GRAY
        )

        # Back button
        back_btn_container = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(100), dp(45)),
            padding=[dp(5), dp(5)],
            pos_hint={'center_y': 0.5}
        )

        with back_btn_container.canvas.before:
            Color(*Colors.LIGHT_GREEN)
            back_bubble_conv = RoundedRectangle(
                pos=back_btn_container.pos,
                size=back_btn_container.size,
                radius=[dp(22)]
            )

        def update_back_bubble_conv(instance, value):
            back_bubble_conv.pos = instance.pos
            back_bubble_conv.size = instance.size

        back_btn_container.bind(
            pos=update_back_bubble_conv,
            size=update_back_bubble_conv
        )

        back_btn = MDFlatButton(
            text='< BACK',
            font_size=Typography.BODY_MEDIUM,
            font_name=Typography.FONT_NAME,
            theme_text_color="Custom",
            text_color=Colors.DARKEST_GRAY,
            size_hint=(1, 1),
            on_release=self.go_back
        )
        back_btn_container.add_widget(back_btn)

        # Title
        title = MDLabel(
            text='CONVERSATIONS',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_LARGE,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            halign='center',
            size_hint_x=1
        )

        # Plus button for creating new conversation
        plus_btn = MDRaisedButton(
            text='NEW CHAT',
            font_size=Typography.BODY_SMALL,
            font_name=Typography.FONT_NAME,
            size_hint=(None, None),
            size=(dp(120), dp(45)),
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            pos_hint={'center_y': 0.5},
            on_release=self._show_new_conversation_dialog
        )

        header.add_widget(back_btn_container)
        header.add_widget(title)
        header.add_widget(plus_btn)
        self.header = header

        # Conversations list area
        self.scroll = MDScrollView(do_scroll_x=False)

        self.conversations_container = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_MEDIUM],
            spacing=Spacing.SPACING_MEDIUM
        )
        self.conversations_container.bind(minimum_height=self.conversations_container.setter('height'))

        #Add the conversations container ONCE to the scroll view
        self.scroll.add_widget(self.conversations_container)

        #Add the header and scrollview to main layout
        self.main_layout.add_widget(self.header)
        self.main_layout.add_widget(self.scroll)
        #add the full layout
        self.add_widget(self.main_layout)

        # Load staff members and saved conversations
        self.load_staff_members()
        self.load_saved_conversations()

    def on_enter(self):
        """Called when entering the screen"""
        self.load_saved_conversations()
        self.refresh_conversations_display()
    
    def load_staff_members(self):
        """Load staff members from API for searching/creating conversations"""
        from api_client import create_api_client

        staff_members = []

        # Try to load from API
        if self.app and hasattr(self.app, 'auth_token') and self.app.auth_token:
            try:
                api_client = create_api_client(self.app)
                users = api_client.get_users(limit=50)

                # Check for None (error) vs empty list (no users)
                if users is not None:
                    # Transform API data
                    for user in users:
                        if user.get('is_active'):
                            staff_members.append({
                                'user_id': user.get('user_id'),
                                'name': f"{user.get('first_name', '')} {user.get('last_name', '')}".strip() or user.get('username'),
                                'role': user.get('role', 'staff').replace('_', ' ').title(),
                                'username': user.get('username')
                            })
                    print(f"Loaded {len(staff_members)} staff members from API")
            except Exception as e:
                print(f"Error loading staff from API: {e}")

        # Fallback to hardcoded list if API fails
        if not staff_members:
            staff_members = [
                {'user_id': 1, 'name': 'John Smith', 'role': 'Veterinarian', 'username': 'jsmith'},
                {'user_id': 2, 'name': 'Sarah Johnson', 'role': 'Animal Handler', 'username': 'sjohnson'},
                {'user_id': 3, 'name': 'Mike Chen', 'role': 'Facility Manager', 'username': 'mchen'},
                {'user_id': 4, 'name': 'Emma Davis', 'role': 'Veterinarian', 'username': 'edavis'},
                {'user_id': 5, 'name': 'Alex Rodriguez', 'role': 'Animal Handler', 'username': 'arodriguez'},
                {'user_id': 6, 'name': 'Lisa Martinez', 'role': 'Veterinary Technician', 'username': 'lmartinez'},
                {'user_id': 7, 'name': 'David Park', 'role': 'Nutrition Specialist', 'username': 'dpark'},
                {'user_id': 8, 'name': 'Jennifer Lee', 'role': 'Behavioral Specialist', 'username': 'jlee'},
                {'user_id': 9, 'name': 'Robert Taylor', 'role': 'Facility Manager', 'username': 'rtaylor'},
                {'user_id': 10, 'name': 'Amanda White', 'role': 'Animal Handler', 'username': 'awhite'},
                {'user_id': 11, 'name': 'Marcus Johnson', 'role': 'Veterinary Assistant', 'username': 'mjohnson'},
                {'user_id': 12, 'name': 'Nicole Brown', 'role': 'Enrichment Coordinator', 'username': 'nbrown'},
            ]

        # Store all staff members for searching when creating conversations
        self.all_staff_members = staff_members

    def load_saved_conversations(self):
        """Load saved conversations from persistent storage"""
        import json
        import os
        from pathlib import Path

        # Get the app data directory
        app_data_dir = Path.home() / '.pawportal'
        app_data_dir.mkdir(exist_ok=True)

        conversations_file = app_data_dir / 'conversations.json'

        # Load from file if it exists
        if conversations_file.exists():
            try:
                with open(conversations_file, 'r') as f:
                    # JSON keys are strings, but we need int keys
                    data = json.load(f)
                    self.saved_conversations = {int(k): v for k, v in data.items()}
                    print(f"Loaded {len(self.saved_conversations)} saved conversations")
            except Exception as e:
                print(f"Error loading conversations: {e}")
                self.saved_conversations = {}
        else:
            self.saved_conversations = {}

    def refresh_conversations_display(self):
        """Refresh the display of saved conversations"""
        self.conversations_container.clear_widgets()

        if not self.saved_conversations:
            # Show empty state message
            empty_label = MDLabel(
                text='No conversations yet.\nTap NEW CHAT to start one!',
                theme_text_color="Custom",
                text_color=Colors.LIGHT_GRAY,
                font_name=Typography.FONT_NAME,
                font_size=Typography.BODY_LARGE,
                halign='center',
                size_hint=(1, None),
                height=dp(100)
            )
            self.conversations_container.add_widget(empty_label)
            return

        # Display all saved conversations
        for user_id, conv_data in self.saved_conversations.items():
            conv_item = self.create_conversation_item(
                conv_data['name'],
                conv_data['role'],
                user_id
            )
            self.conversations_container.add_widget(conv_item)

    def save_conversations(self):
        """Save conversations to persistent storage"""
        import json
        from pathlib import Path

        # Get the app data directory
        app_data_dir = Path.home() / '.pawportal'
        app_data_dir.mkdir(exist_ok=True)

        conversations_file = app_data_dir / 'conversations.json'

        try:
            # Convert int keys to strings for JSON
            data = {str(k): v for k, v in self.saved_conversations.items()}
            with open(conversations_file, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"Saved {len(self.saved_conversations)} conversations")
        except Exception as e:
            print(f"Error saving conversations: {e}")

    def _show_new_conversation_dialog(self, instance):
        """Show dialog to create a new conversation"""
        from kivymd.uix.dialog import MDDialog

        # Create search field in dialog
        search_field = MDTextField(
            hint_text='Search contacts...',
            mode='rectangle',
            size_hint_y=None,
            height=dp(50),
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN
        )

        # Create scrollable list of contacts
        contacts_scroll = MDScrollView(do_scroll_x=False)
        contacts_list = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=Spacing.SPACING_SMALL,
            padding=[Spacing.SPACING_SMALL, Spacing.SPACING_SMALL],
            md_bg_color=Colors.DARKEST_GRAY
        )
        contacts_list.bind(minimum_height=contacts_list.setter('height'))

        # Add staff members to the list
        for staff in self.all_staff_members:
            contact_item = self._create_contact_item(staff, contacts_list)
            contacts_list.add_widget(contact_item)

        contacts_scroll.add_widget(contacts_list)

        # Create dialog content with proper layout and spacing
        dialog_content = MDBoxLayout(
            orientation='vertical',
            spacing=Spacing.SPACING_MEDIUM,
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_MEDIUM],
            md_bg_color=Colors.DARKEST_GRAY,
            size_hint_y=None,
            height=dp(500)
        )
        dialog_content.add_widget(search_field)
        dialog_content.add_widget(contacts_scroll)

        # Create cancel button
        cancel_btn = MDRaisedButton(
            text="CANCEL",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            md_bg_color=Colors.MEDIUM_GRAY,
            text_color=Colors.WHITE
        )

        # Create dialog with theme background
        dialog = MDDialog(
            title='Select Contact',
            type='custom',
            content_cls=dialog_content,
            size_hint=(0.85, None),
            height=dp(600),
            buttons=[cancel_btn],
            md_bg_color=Colors.DARKEST_GRAY
        )

        # Store reference to search field and contacts list for filtering
        dialog.search_field = search_field
        dialog.contacts_list = contacts_list
        dialog.all_staff = self.all_staff_members
        dialog.conversations_screen = self

        # Bind search field to filter
        search_field.bind(text=lambda inst, val: self._filter_contacts_in_dialog(dialog, val))

        # Bind cancel button to dismiss
        cancel_btn.bind(on_release=dialog.dismiss)

        dialog.open()

    def _create_contact_item(self, staff, contacts_list):
        """Create a contact item in the contact selection list"""
        item_container = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(70),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            spacing=dp(6),
            md_bg_color=Colors.DARK_GRAY,
            radius=[10, 10, 10, 10]
        )

        # Add hover effect border
        with item_container.canvas.before:
            Color(*Colors.LIGHT_GREEN, 0.3)
            item_bg = RoundedRectangle(
                pos=item_container.pos,
                size=item_container.size,
                radius=[10, 10, 10, 10]
            )

        def update_bg(instance, value):
            item_bg.pos = instance.pos
            item_bg.size = instance.size

        item_container.bind(pos=update_bg, size=update_bg)

        # Name label
        name_label = MDLabel(
            text=staff['name'],
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_LARGE,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            bold=True,
            halign='left',
            size_hint_y=None,
            height=dp(30),
            padding=[dp(5), 0]
        )

        # Role label
        role_label = MDLabel(
            text=staff['role'],
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            halign='left',
            size_hint_y=None,
            height=dp(24),
            padding=[dp(5), 0]
        )

        item_container.add_widget(name_label)
        item_container.add_widget(role_label)

        # Store staff data and bind touch
        item_container.staff_data = staff
        item_container.bind(on_touch_down=lambda w, t: self._on_contact_selected(w, t))

        return item_container

    def _filter_contacts_in_dialog(self, dialog, search_text):
        """Filter contacts in the dialog"""
        search_text = search_text.lower().strip()
        dialog.contacts_list.clear_widgets()

        filtered = [
            staff for staff in dialog.all_staff
            if not search_text or
            search_text in staff['name'].lower() or
            search_text in staff['role'].lower() or
            search_text in staff.get('username', '').lower()
        ]

        for staff in filtered:
            contact_item = self._create_contact_item(staff, dialog.contacts_list)
            dialog.contacts_list.add_widget(contact_item)

    def _on_contact_selected(self, widget, touch):
        """Handle contact selection in dialog"""
        if hasattr(widget, 'staff_data') and widget.collide_point(*touch.pos):
            staff = widget.staff_data
            # Close the parent dialog
            # Find and dismiss the dialog
            parent = widget.parent
            while parent:
                if hasattr(parent, 'parent') and hasattr(parent.parent, 'dismiss'):
                    try:
                        parent.parent.dismiss()
                        break
                    except:
                        pass
                parent = parent.parent if hasattr(parent, 'parent') else None

            # Show the conversation start dialog
            self._show_conversation_start_dialog(staff)

    def create_conversation_item(self, name: str, role: str, user_id: int) -> MDBoxLayout:
        """Create a conversation list item for a saved conversation"""
        # Main horizontal container
        item = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(75),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            spacing=Spacing.SPACING_MEDIUM,
            md_bg_color=Colors.DARK_GRAY,
            radius=[12, 12, 12, 12]
        )

        # Add colored left border accent
        with item.canvas.before:
            Color(*Colors.LIGHT_GREEN)
            item_accent = RoundedRectangle(
                pos=item.pos,
                size=(dp(4), item.height),
                radius=[12, 0, 0, 12]
            )

        def update_accent(instance, value):
            item_accent.pos = instance.pos
            item_accent.size = (dp(4), instance.height)

        item.bind(pos=update_accent, size=update_accent)

        # Avatar circle
        avatar_box = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(42), dp(42)),
            pos_hint={'center_y': 0.5}
        )
        
        with avatar_box.canvas.before:
            Color(*Colors.DARK_GREEN)
            avatar_circle = Ellipse(pos=avatar_box.pos, size=avatar_box.size)
        
        avatar_box.bind(
            pos=lambda i, v: setattr(avatar_circle, 'pos', v),
            size=lambda i, v: setattr(avatar_circle, 'size', v)
        )

        # Person info
        info_container = MDBoxLayout(
            orientation='vertical',
            size_hint_x=1,
            spacing=dp(4),
            padding=[dp(8), 0]
        )

        # Person name
        name_label = MDLabel(
            text=name,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_LARGE,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='left',
            size_hint_y=None,
            height=dp(28),
            padding=[dp(5), 0]
        )

        # Role
        role_label = MDLabel(
            text=role,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GRAY,
            halign='left',
            size_hint_y=None,
            height=dp(24),
            padding=[dp(5), 0]
        )

        info_container.add_widget(name_label)
        info_container.add_widget(role_label)

        item.add_widget(avatar_box)
        item.add_widget(info_container)

        # Delete button on the right
        delete_btn = MDFlatButton(
            text='DELETE',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.RED,
            size_hint=(None, None),
            size=(dp(80), dp(40)),
            pos_hint={'center_y': 0.5}
        )
        delete_btn.user_id = user_id
        delete_btn.conversation_name = name
        delete_btn.bind(on_release=self._on_delete_conversation)

        item.add_widget(delete_btn)

        # Store data and make clickable
        item.conversation_name = name
        item.conversation_role = role
        item.conversation_user_id = user_id
        item.bind(on_touch_down=self._on_conversation_item_touch)

        return item

    def _on_conversation_item_touch(self, widget, touch):
        """Handle touch on a saved conversation"""
        if widget.collide_point(*touch.pos):
            # Check if touch is on the delete button
            for child in widget.children:
                if isinstance(child, MDIconButton) and child.collide_point(*touch.pos):
                    # Don't open conversation if delete button is clicked
                    return False

            # Get messages for this conversation
            user_id = widget.conversation_user_id
            messages = self.saved_conversations.get(user_id, {}).get('messages', [])
            # Open the conversation with messages
            self.on_conversation_selected(
                widget.conversation_name,
                widget.conversation_role,
                user_id,
                messages
            )
            return True

    def _on_delete_conversation(self, button):
        """Handle delete conversation button click"""
        from kivymd.uix.dialog import MDDialog

        user_id = button.user_id
        conversation_name = button.conversation_name

        # Create confirmation dialog
        dialog_content = MDBoxLayout(
            orientation='vertical',
            spacing=dp(15),
            padding=dp(20),
            md_bg_color=Colors.DARK_GRAY,
            size_hint_y=None,
            height=dp(150)
        )

        # Confirmation text
        confirm_label = Label(
            text=f"Delete conversation with {conversation_name}?",
            color=Colors.WHITE,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(60)
        )
        confirm_label.bind(size=confirm_label.setter('text_size'))

        warning_label = Label(
            text="This action cannot be undone.",
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(40)
        )
        warning_label.bind(size=warning_label.setter('text_size'))

        dialog_content.add_widget(confirm_label)
        dialog_content.add_widget(warning_label)

        # Create buttons
        cancel_btn = MDFlatButton(
            text="Cancel",
            font_name=Typography.FONT_NAME,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN
        )
        delete_btn = MDRaisedButton(
            text="Delete",
            font_name=Typography.FONT_NAME,
            md_bg_color=(1, 0.3, 0.3, 1),  # Red color for delete
            text_color=Colors.WHITE
        )

        # Create dialog
        dialog = MDDialog(
            title='Delete Conversation',
            type='custom',
            content_cls=dialog_content,
            size_hint=(0.85, 0.5),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            buttons=[cancel_btn, delete_btn],
            md_bg_color=Colors.DARK_GRAY
        )

        # Bind buttons
        cancel_btn.bind(on_release=dialog.dismiss)
        delete_btn.bind(on_release=lambda btn: self._confirm_delete_conversation(dialog, user_id))

        dialog.open()

    def _confirm_delete_conversation(self, dialog, user_id):
        """Confirm and delete the conversation"""
        # Remove conversation from storage
        if user_id in self.saved_conversations:
            del self.saved_conversations[user_id]

        # Save changes
        self.save_conversations()

        # Close dialog
        dialog.dismiss()

        # Refresh the conversations display
        self.refresh_conversations_display()

    def _show_conversation_start_dialog(self, staff):
        """Show dialog to start a new conversation with selected contact"""
        from kivymd.uix.dialog import MDDialog

        # Create dialog content with theme background
        dialog_content = MDBoxLayout(
            orientation='vertical',
            spacing=dp(18),
            padding=dp(20),
            md_bg_color=Colors.DARK_GRAY,
            size_hint_y=None,
            height=dp(360)
        )

        # Header container for contact info
        header_container = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(80),
            spacing=dp(6)
        )

        # Contact name display
        name_label = Label(
            text=staff['name'],
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(40),
            bold=True
        )
        name_label.bind(size=name_label.setter('text_size'))

        # Role label
        role_label = Label(
            text=staff['role'],
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(24)
        )
        role_label.bind(size=role_label.setter('text_size'))

        header_container.add_widget(name_label)
        header_container.add_widget(role_label)

        # Message input field with theme styling
        message_field = MDTextField(
            hint_text='Type your first message...',
            mode='rectangle',
            size_hint_y=None,
            height=dp(100),
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            text_color_normal=Colors.LIGHT_GRAY,
            text_color_focus=Colors.WHITE,
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            hint_text_color_normal=Colors.MEDIUM_GRAY,
            multiline=True
        )

        dialog_content.add_widget(header_container)
        dialog_content.add_widget(message_field)

        # Create buttons with theme styling
        cancel_btn = MDFlatButton(
            text="Cancel",
            font_name=Typography.FONT_NAME,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN
        )
        start_btn = MDRaisedButton(
            text="Start Chat",
            font_name=Typography.FONT_NAME,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY
        )

        # Create dialog with theme background
        dialog = MDDialog(
            title='Start Conversation',
            type='custom',
            content_cls=dialog_content,
            size_hint=(0.9, 0.6),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            buttons=[cancel_btn, start_btn],
            md_bg_color=Colors.DARK_GRAY
        )

        # Store data
        dialog.staff = staff
        dialog.message_field = message_field
        dialog.conversations_screen = self

        # Bind buttons
        cancel_btn.bind(on_release=dialog.dismiss)
        start_btn.bind(on_release=lambda btn: self._save_conversation_and_open(dialog, staff, message_field.text))

        dialog.open()

    def _save_conversation_and_open(self, dialog, staff, first_message):
        """Save the conversation and open the chat"""
        user_id = staff['user_id']

        # Save conversation if not already exists
        if user_id not in self.saved_conversations:
            self.saved_conversations[user_id] = {
                'name': staff['name'],
                'role': staff['role'],
                'messages': []
            }

        # Add the first message to the conversation
        if first_message.strip():
            self.saved_conversations[user_id]['messages'].append({
                'sender': 'user',
                'text': first_message.strip()
            })

        # Save conversations to persistent storage
        self.save_conversations()

        # Close dialog
        dialog.dismiss()

        # Refresh conversations display
        self.refresh_conversations_display()

        # Open the chat with messages
        messages = self.saved_conversations[user_id].get('messages', [])
        self.on_conversation_selected(staff['name'], staff['role'], user_id, messages)

    def on_conversation_selected(self, name: str, role: str, user_id: int = None, messages: list = None):
        """Handle conversation selection - navigate to chat screen"""
        if self.chat_screen:
            # Update chat screen with selected person
            self.chat_screen.selected_person = name
            self.chat_screen.selected_role = role
            self.chat_screen.selected_user_id = user_id
            self.chat_screen.conversation_messages = messages if messages else []
            self.chat_screen.update_chat_header()
            # Navigate to chat screen
            if self.app:
                self.app.go('chat')

    def go_back(self, instance):
        """Navigate back to dashboard"""
        if self.app:
            self.app.go('dashboard')
