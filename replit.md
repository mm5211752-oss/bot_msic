# Overview

This is a Highrise bot application built with Python that manages a virtual room environment. The bot provides automated user interaction, custom welcomes, teleportation commands, user role management (admins, VIPs, moderators), and various room-specific features. It uses the official Highrise Bot SDK to interact with the Highrise platform and includes a Flask-based keep-alive web server for continuous uptime monitoring.

**Recent Updates (Nov 22, 2025 - Latest):**
- **Complete Code Cleanup**: Removed all unused module files
  - Deleted 19 unused module files including: emotes_manager, emote_timing_manager, moderator_commands, position_manager, user_commands, user_manager, vip_commands, and all other unused modules
  - Cleaned up __init__.py and __init_.py
  - Removed __pycache__ directory
  - Modules folder now empty (legacy structure not needed)
  - Main bot logic is now self-contained in main.py only
  - ✅ Verified bot functionality: Fully operational after cleanup

- **Room Design System Removed**: User requested removal of entire room design system
  - Deleted modules/room_designer.py and modules/room_commands.py
  - Removed all room design commands: design, ديزاين, furniture, أثاث
  - Removed room edit commands: `room edit wall`, `room edit floor`
  - Removed roominfo/معلومات commands
  - Preserved room_commands.json system for custom teleport locations (add/del/نقل تحت/نص/فوق/vr)
  - Bot fully operational with custom teleports intact

- **AI Features Removed**: All artificial intelligence features eliminated
  - Deleted modules/ai_chat_manager.py and modules/ai_assistant_manager.py
  - Removed all Google Gemini API integrations
  - Cleaned up AI imports from main.py
  - Removed generate_ai_response() function and all AI-related logic
  - Bot operates with pure command-based responses

**Previous Updates (Nov 20, 2025):**
- **Critical Spam Stop Fix**: Completely fixed the spam stop command
  - Removed exception swallowing that prevented task cancellation
  - `asyncio.CancelledError` now propagates correctly
  - Added multiple Arabic stop aliases: stop, ستوب, توقف, إيقاف
  - Stop command now works instantly and reliably
  
- **API Rate Limiting & Caching**: Protection against high-traffic disconnections
  - Implemented `get_room_users_cached()` with 2-second cache duration
  - Dramatically reduces API load in crowded rooms
  - Teleport commands now use cached data (teleport_to_user, teleport_user_next_to)
  - Fallback to stale cache if API errors occur
  - Prevents "closing transport" errors during high user activity
  
- **Startup Dance Feature**: Bot performs random dance when starting
  - Automatic random emote selection on `on_start` event
  - Visual confirmation that bot is ready
  - Uses existing emote library (175+ dances)
  
- **Enhanced Connection Stability**: Major improvements to heartbeat system
  - Increased heartbeat interval to 90 seconds (reduced server load)
  - Improved error handling for "closing transport" errors
  - Better handling of high-traffic scenarios with many users
  - Reset mechanism for consecutive failures instead of breaking
  - Safer async task management for auto_tip and heartbeat

- **New Commands Added**:
  - `invite [message]`: Send room invitations to contact list members
  - `del تحت/فوق/نص/vr`: Delete saved teleport locations
  - `rules/قوانين`: Display room rules and guidelines in DMs
  
- **Fixed Critical Bugs**:
  - Fixed `random` command error (wrong variable order in tuple unpacking)
  - Improved spam command with error recovery and continuation
  - Better error handling throughout the codebase
  
- **Enhanced Features**:
  - Added 35+ new emotes/dances to the list (total: 175+ emotes)
  - Welcome message for first-time DM users with quick help guide
  - Updated help menu with all new commands
  - Spam command now continues even if errors occur
  - Better logging for spam message count
  
- **Improved User Experience**:
  - Automatic welcome DM when users first message the bot
  - Room rules accessible via DM
  - Complete command list in both Arabic and English
  - Clearer error messages and user feedback

**Previous Updates (Nov 10, 2025):**
- **Owner System**: Implemented hierarchical permission system with automatic seeding
- **Gold Distribution Commands**: Added 3 tip command variants for admins
- Enhanced connection stability with heartbeat mechanism and exponential backoff
- Fixed critical equip command bug preventing outfit data loss

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Bot Framework

**Problem**: Need to create an interactive bot for the Highrise virtual world platform.

**Solution**: Built on the official `highrise-bot-sdk` (v24.1.0) using the `BaseBot` class architecture. The main bot logic extends Highrise's base classes to handle events, user interactions, and room management.

**Rationale**: Using the official SDK ensures compatibility with Highrise's API and provides built-in event handlers for common bot operations like user joins, messages, and movements.

## Configuration Management

**Problem**: Need flexible, runtime-configurable bot behavior without code changes.

**Solution**: JSON-based configuration system with separate files for different aspects:
- User roles and permissions (`admins.json`, `vip_users.json`, `allowed_vip_users.json`, `allowed_swms.json`)
- User restrictions (`banned_users.json`)
- Feature settings (`room_commands.json`, `settings.json`, `teleports.json`)
- Customizations (`special_welcomes.json`, `outfits.json`, `bot_position.json`)
- State tracking (`contact_list.json`)

**Rationale**: Separating configuration into JSON files allows for:
- Easy modification without touching code
- Runtime reloading of settings
- Clear separation of concerns
- Version control friendly configuration management

**Pros**: Simple to understand, easy to modify, human-readable
**Cons**: No built-in validation, potential for file corruption, manual schema management

## State Persistence

**Problem**: Track user interactions and bot state across restarts.

**Solution**: File-based JSON persistence for contact lists and user data. The `contact_list.json` tracks users who have interacted with the bot, with load/save functions managing the persistence layer.

**Rationale**: Lightweight persistence suitable for small-to-medium scale bot operations without requiring a full database setup.

**Alternatives Considered**: 
- Database (SQLite/PostgreSQL): More robust but adds complexity
- In-memory only: Simpler but loses data on restart

**Pros**: No external dependencies, simple implementation
**Cons**: Not suitable for high-frequency writes, potential race conditions, limited query capabilities

## Connection Stability & Uptime Management

**Problem**: Ensure continuous bot operation, prevent disconnections, and provide health monitoring especially under high-traffic conditions.

**Solution**: Passive monitoring approach (Nov 20, 2025 update):
1. **Passive Heartbeat**: Lightweight status logging every 5 minutes
   - No active probing or heavy API calls
   - Relies on Highrise SDK's built-in WebSocket keepalive
   - Prevents connection drops during high-traffic scenarios
   - Simple periodic logging: "💓 Heartbeat: Bot running at HH:MM:SS"
   - Helps detect connection issues early

2. **Exponential Backoff Reconnection**: Smart reconnection strategy
   - Starts at 5 seconds, doubles each failure (5s → 10s → 20s → 40s → ...)
   - Caps at 300 seconds (5 minutes)
   - Adds random jitter to avoid thundering herd
   - Reinitializes bot instance after 5+ consecutive failures

3. **Flask Keep-Alive Server** (`webserver.py`):
   - Health check endpoint (`/health`) with uptime tracking
   - Basic alive indicator (`/`)
   - JSON response with status information
   - Runs in daemon thread to avoid blocking bot

**Rationale**: Hosting platforms can terminate idle connections. The combination of passive monitoring, intelligent reconnection, and HTTP keep-alive ensures maximum uptime without causing disconnections under high user load.

**Design Decision**: Previous approach used active probing (`get_room_users()`) every 60-90 seconds, which triggered connection errors when many users joined simultaneously. The new passive approach eliminates this issue by trusting the SDK's built-in WebSocket keepalive mechanism.

**Pros**: Highly resilient to network issues, automatic recovery, platform-agnostic, no disconnections under load
**Cons**: Less immediate detection of connection issues (relies on SDK), but trade-off is worth the stability gain

## Multi-Language Support

**Problem**: Support users from different language backgrounds.

**Solution**: Language configuration system (`settings.json`) with `welcome_lang` parameter, currently supporting Arabic ("ar") content as evidenced by the Arabic welcome messages in `special_welcomes.json`.

**Rationale**: Allows the bot to operate in different linguistic contexts while maintaining a single codebase.

## Role-Based Access Control

**Problem**: Differentiate user permissions and access levels.

**Solution**: Multiple JSON files define user roles with hierarchical permissions:
- `owners.json`: Bot owners (highest privilege level) - automatically seeds "q.xx"
  - Usernames normalized (strip @, lowercase) for consistent comparison
  - Can manage other owners and all admin functions
- `admins.json`: Administrative access (second level)
  - Can use all admin commands except owner management
- `vip_users.json`: VIP user list
- `allowed_vip_users.json`: Pre-approved VIP candidates
- `allowed_swms.json`: Specific feature access
- `banned_users.json`: User restrictions with ID mapping

**Rationale**: Hierarchical permission system (Owner > Admin > VIP > User) provides fine-grained control with proper separation of privileges. Automatic owner seeding prevents bootstrap lockout scenarios.

**Permission Hierarchy**: Owner permissions checked first, then admin, ensuring owners always have priority access to bot management.

## Position and Teleportation System

**Problem**: Manage bot and user positioning within the virtual room.

**Solution**: 
- `bot_position.json`: Stores bot's default spawn location (x, y, z coordinates + facing direction)
- `teleports.json`: Defines named teleport destinations for different user roles (vip, admin, mod)
- `room_commands.json`: Maps text commands to positions with enable/disable toggles

**Rationale**: Coordinate-based system matches Highrise's 3D room architecture. Role-based teleports provide VIP/admin benefits while room commands enable custom navigation.

## Customization System

**Problem**: Allow personalized experiences for specific users.

**Solution**: 
- `special_welcomes.json`: Custom welcome messages per user with attribution tracking
- `outfits.json`: Bot appearance configuration with clothing items array
  - **Critical Fix (Nov 2025)**: Auto-save now uses `max(existing_ids) + 1` to prevent ID collisions when outfits are deleted

**Rationale**: Personalization increases user engagement and allows the bot to reflect the community's character.

## Available Commands

### Owner Commands (Highest Privilege)
- **addowner @username**: Add a new bot owner (normalizes username automatically)
- **removeowner @username**: Remove a bot owner
- **listowners**: Display all current bot owners
- All admin commands below

### Admin Commands (Arabic & English)
- **invite [message]**: Send invites to contact list users
- **say <message>** or **1 <message>** (via whisper): Make bot speak in room
- **spam <message>**: Repeat a message continuously
- **stop**: Stop spam/follow/emotes
- **follow @username** / **الحق @username** / **اتبع @username**: Follow a user continuously
- **equip @username** or **equip [number]**: Copy user/bot outfit or wear saved outfit
- **delequip [number]**: Delete saved outfit
- **tip @username amount**: Send gold to a specific user (1-10,000 range)
- **tip [number] amount**: Send gold to random number of users (1-10,000 range)
- **tip all amount**: Send gold to everyone in the room (1-10,000 range)

### Public Commands
- **ping** / **بينج**: Check bot response time
- **uptime** / **وقت_التشغيل**: Show how long bot has been running
- **info @username** / **معلومات @username**: Get user information (ID, position, role)

### Contact List Tracking
The bot automatically adds users to `contact_list.json` when they:
- Send a DM (whisper) to the bot
- Tip the bot gold

This list is used for the invite system.

# External Dependencies

## Highrise Platform Integration

- **highrise-bot-sdk** (v24.1.0): Official SDK for Highrise bot development
  - Provides event-driven architecture
  - Handles WebSocket connections to Highrise servers
  - Manages user models, positions, and room interactions

## Web Framework

- **Flask** (v3.1.2): Lightweight WSGI web application framework
  - Used for keep-alive server
  - Provides health check endpoints
  - Runs in separate thread to avoid blocking bot operations

## HTTP Client

- **aiohttp** (v3.9.5): Asynchronous HTTP client/server framework
  - Likely used for async HTTP requests within bot operations
  - **multidict** (v6.0.4): Required dependency for aiohttp

## Data Storage

- **File-based JSON storage**: No database required
  - All configuration and state stored in local JSON files
  - Suitable for small-scale deployments
  - Note: If scaling is required, migration to PostgreSQL or similar database should be considered

## Deployment Platform

- Designed for **Replit** or similar platforms that require HTTP keep-alive
- Web server runs on port 8080 for platform health checks