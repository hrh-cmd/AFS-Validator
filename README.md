# AFS Validator 🚀

A modern, desktop-based utility designed to validate and send **Trustpilot Automatic Feedback Service (AFS)** invitations. Built with **Python** and **[Flet](https://flet.dev)** (Flutter UI for Python), it provides a premium, GitHub-inspired interface for managing email payloads and testing AgentMail integrations.

## 🌟 Key Features

- **GitHub Dark Theme**: A sleek, modern UI designed for high readability.
- **Real-time Preview**: Instantly see your HTML/JSON payload as you adjust parameters.
- **JSON Validator**: Integrated 2-column validator to check payloads against official Trustpilot schemas.
- **AgentMail Integration**: Send test invitations directly from the app using the AgentMail API.
- **Flexible Modes**: Support for both "Send AFS Direct" and standard BCC-based invitations.
- **Dynamic Parameters**: Easily toggle and edit invitation details (Template IDs, Locales, SKUs, etc.).

---

## 🛠️ Installation & Setup

This project uses [uv](https://github.com/astral-sh/uv) for high-performance dependency management.

### 1. Prerequisites
- Python 3.12+
- `uv` installed on your system.

### 2. Clone and Setup
```bash
git clone <repository-url>
cd AFS
uv sync
```

### 3. Configuration
Copy the example configuration to create your local `config.toml`:
```bash
cp config.example.toml config.toml
```
(If you skip this, the app creates a default `config.toml` on first launch.) Edit it to include your:
- `agentmail_api_key`
- `agentmail_inbox_id` (e.g., `your-inbox@agentmail.to`)

---

## 🚀 Running the App

Launch the application using `uv`:
```bash
uv run flet run src/main.py        # add -r to hot-reload on file changes
```

## 📦 Building Desktop Apps

Native apps are built with `flet build`, which downloads the matching Flutter SDK on first use.
Each platform must be built on that OS (macOS needs Xcode + CocoaPods, Windows needs Visual Studio with
"Desktop development with C++", Linux needs the GTK toolchain listed in `.github/workflows/build.yml`).

```bash
uv run flet build macos     # or: windows, linux
```

Output goes to `build/<platform>`. Packaged apps store `config.toml` in the per-app data folder
(`FLET_APP_STORAGE_DATA`) rather than next to the executable.

### Releases
Pushing a `v*` tag runs the **Build Executables** workflow, which builds macOS, Windows and Linux
and attaches the zips to the GitHub release:
```bash
git tag -a v2.0.0 -m "Release 2.0.0" && git push origin v2.0.0
```

## 🗂️ Project Layout

```
src/
  main.py                  # Flet entry point
  assets/                  # App icons (icon.png, icon_macos.icns, icon_windows.ico)
  controllers/             # MainController – wires views to models
  models/                  # Config, payload builder, JSON schema validation, AgentMail
  views/                   # Panels, dialogs and shared theme
```

---

## 📖 How to Use

### 1. Left Panel: Email Settings
- **AFS Email**: The Trustpilot AFS address for your account.
- **Invitation Type**: Select between Service, Product, or SKU-based reviews.
- **To/BCC Status**: Real-time feedback on where the email is being sent based on your "Direct" settings.

### 2. Center Panel: Payload Preview
- View the generated HTML and JSON script tag that will be sent to AFS.

### 3. Right Panel: Parameters
- Toggle specific JSON fields (like `locationId`, `productSkus`, or `tags`).
- Edit values; the preview updates automatically.

### 4. Action Buttons
- **Validate JSON**: Opens a specialized window to paste and validate any JSON snippet.
- **Settings**: Configure your AgentMail credentials and global toggles (Send Direct, Random Ref).
- **Send Email**: Triggers the actual email send via AgentMail.

---

## 🏗️ Architecture

```mermaid
graph TD
    Main[main.py] --> Controller[MainController]
    Controller --> Config[ConfigManager]
    Controller --> Payload[PayloadBuilder]
    Controller --> Email[EmailService]
    Controller --> MainView[MainView]
    Controller --> Dialogs[SettingsDialog / ValidateJsonDialog]

    subgraph View Layer
        MainView --> Menu[MenuPanel]
        MainView --> Preview[PreviewPanel]
        MainView --> Params[ParametersPanel]
    end
    
    subgraph Model Layer
        Payload --> Schema[JSON Schema]
        Email --> AgentMailLib[AgentMail Library]
    end
```

---

## 🔄 Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as Flet UI
    participant Ctrl as Controller
    participant Builder as Payload Builder
    participant Service as Email Service

    User->>UI: Update Parameters
    UI->>Ctrl: on_input_changed
    Ctrl->>Builder: Generate Payload
    Builder-->>UI: Update Preview
    
    User->>UI: Click Send Email
    UI->>Ctrl: send_email
    Ctrl->>Service: send(payload)
    Service->>AgentMail: Send via API
    AgentMail-->>Service: 200 OK
    Service-->>UI: Show Success Snackbar
```

---

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.
