# Project DEXTER

## Master Development Plan --- Windows Autonomous Desktop AI Agent

**Platform:** Windows 11\
**Language:** Python 3.11\
**Hardware target:** RTX 3050 (4 GB VRAM), 16 GB RAM\
**AI architecture:** Hybrid local and cloud using Ollama and Groq

## 1. Project vision

Dexter will become a personal Windows desktop AI agent. It should
understand voice and text instructions, observe the desktop, plan tasks,
operate applications, verify results, recover from errors, and ask for
clarification or permission when needed.

The goal is to complete useful multi-step computer tasks---not merely
answer questions or launch applications. This is an independent project
inspired by the computer-use experience sought from GPT Skydive;
identical performance or proprietary capabilities are not assumed.

Example tasks: - Open Chrome and research Python interview questions. -
Open a VS Code project, inspect an error, and help fix it. - Find and
open the latest resume. - Create an Excel workbook from supplied data
and save it. - Stop, accept a correction, and safely change direction.

## 2. Existing foundation

The following components have already been built and individually tested
to varying degrees:

  -----------------------------------------------------------------------
  Component                           Existing implementation
  ----------------------------------- -----------------------------------
  Hybrid AI                           Ollama with Qwen 2.5 3B and Groq

  AI router                           Keyword-based local/cloud selection
                                      and in-memory history

  Speech-to-text                      Faster-Whisper

  Text-to-speech                      Piper

  Wake word                           Custom "Hey Dexter" ONNX model with
                                      OpenWakeWord

  Voice activity detection            WebRTC VAD

  Application launcher                Windows Start Menu and desktop
                                      shortcut discovery

  Keyboard and mouse                  PyAutoGUI controls

  Screen capture                      PyAutoGUI screenshots

  Screen understanding                Qwen2.5-VL through Ollama

  File/folder management              Search across available drives;
                                      open folders and files
  -----------------------------------------------------------------------

### Known issues to stabilize

-   Voice commands sometimes fall through to the general AI model
    instead of a desktop tool.
-   Application requests can be confused with file requests.
-   Speech recognition can mishear application and drive names.
-   Application matching can suggest the wrong application.
-   Some desktop commands receive long conversational answers.
-   Integration and initialization need review, including `sample_rate`,
    `ApplicationControl`, and `FolderControl`.

Existing working features should not be discarded without a clear
reason.

## 3. Master development roadmap

Complete each phase in order. Implement, test, document, and commit each
milestone before moving forward.

### Phase 0 --- Backup and stabilization

**Purpose:** Protect the current project and establish a dependable
baseline.

Tasks: 1. Push the complete project to GitHub. 2. Review `.gitignore`;
exclude `.env`, virtual environments, caches, logs, and generated files.
3. Keep required assets such as the custom wake-word model where
appropriate. 4. Ensure `.env.example` contains placeholders only. 5.
Review imports, initialization, and module integration. 6. Add or
improve tests for existing modules. 7. Record working features and known
limitations.

**Deliverable:** Stable, recoverable Dexter baseline in GitHub.

### Phase 1 --- Intelligent command understanding

**Purpose:** Reliably understand natural-language instructions.

Tasks: 1. Add an intent-understanding layer before general AI
conversation. 2. Identify intents such as open application, search/open
file, screen inspection, click, type, and general question. 3. Extract
entities such as application names, filenames, folders, and targets. 4.
Normalize common speech-recognition variations and filler words. 5.
Distinguish application requests from file requests. 6. Add application
aliases and carefully controlled fuzzy matching. 7. Ask concise
clarification questions when intent or target is ambiguous. 8. Keep
action responses brief; use the general AI for genuine questions and
reasoning.

**Deliverable:** Reliable command routing.

### Phase 2 --- Agent brain and planning engine

Tasks: 1. Build an agent controller. 2. Convert user goals into
structured plans. 3. Select tools based on the task and desktop state.
4. Maintain task state and execution history. 5. Support multi-step
instructions. 6. Allow interruption, cancellation, and redirection. 7.
Validate proposed actions before execution.

**Deliverable:** Dexter can plan and coordinate tasks.

### Phase 3 --- Desktop perception engine

Tasks: 1. Build a screen-observation component. 2. Capture screenshots
efficiently. 3. Identify the active window and application. 4. Read
visible text with OCR where appropriate. 5. Identify buttons, menus,
text fields, dialogs, and UI elements. 6. Track relevant changes after
actions. 7. Combine visual understanding with Windows UI Automation
where available.

**Deliverable:** Dexter understands the current desktop state.

### Phase 4 --- Intelligent computer control

Tasks: 1. Improve mouse and keyboard actions. 2. Identify and interact
with visual targets. 3. Navigate application windows and dialogs. 4.
Support clicking, typing, scrolling, dragging, and dropping. 5. Handle
unexpected pop-ups and common errors. 6. Verify important actions after
execution. 7. Prefer reliable UI elements over fixed coordinates when
possible.

**Deliverable:** Dexter operates applications and verifies actions.

### Phase 5 --- Autonomous task execution

Core loop: **Plan → Act → Observe → Verify → Continue or Recover**

Tasks: 1. Execute sequences of planned actions. 2. Observe results after
meaningful actions. 3. Check whether each step succeeded. 4. Retry or
choose a safe alternative when appropriate. 5. Ask for help when the
task cannot safely continue. 6. Preserve task state when interrupted. 7.
Provide concise progress updates.

**Deliverable:** Dexter completes multi-step desktop tasks.

### Phase 6 --- Advanced file and application intelligence

Tasks: 1. Improve natural-language file search. 2. Search filenames,
keywords, and supported locations. 3. Disambiguate multiple matching
files. 4. Read supported document formats. 5. Create and edit documents
and spreadsheets. 6. Organize files and folders. 7. Open, save, and
manage application documents. 8. Handle unsaved changes safely. 9.
Require confirmation before deleting or overwriting important data.

**Deliverable:** Useful file and document workflows.

### Phase 7 --- Persistent memory

Tasks: 1. Use SQLite initially. 2. Store task history and relevant
outcomes. 3. Remember useful preferences when appropriate. 4. Retrieve
relevant past project and task context. 5. Separate temporary
conversation history from persistent memory. 6. Provide ways to inspect
and control stored information.

**Deliverable:** Useful cross-session memory.

### Phase 8 --- Dexter desktop interface

Tasks: 1. Build a desktop application using PySide6. 2. Create a
floating assistant window. 3. Show microphone and voice activity states.
4. Display current task and progress. 5. Show action history and
relevant observations. 6. Add pause, resume, and stop controls. 7.
Support text and voice input. 8. Explore optional screen annotations.

**Deliverable:** A polished Windows desktop companion.

### Phase 9 --- Safety, performance, and reliability

Tasks: 1. Implement permissions and confirmations. 2. Require
confirmation for consequential actions such as sending messages,
submitting forms, purchases, and deletion. 3. Protect API keys and
credentials. 4. Avoid exposing passwords and secrets in logs or
screenshots. 5. Add sensible local/cloud fallback. 6. Manage limited
VRAM and avoid loading multiple large models unnecessarily. 7. Add
structured logging and error handling. 8. Expand automated and
end-to-end tests. 9. Test interruption, recovery, and failure scenarios.
10. Document setup, configuration, limitations, and recovery.

**Deliverable:** A safer, reliable, resource-aware desktop agent.

## 4. Target architecture

``` text
Voice / Text Interface
  - Faster-Whisper
  - Piper
  - PySide6
          |
          v
Intent Understanding Engine
  - Intent classification
  - Entity extraction
  - Context and clarification
          |
          v
Agent Brain
  - Planning and reasoning
  - Task state
  - Model selection
          |
          v
Tool Orchestrator
  - Action validation
  - Permission checks
  - Approved tool execution
          |
     +----+-------------------+
     |                        |
     v                        v
Perception                Computer Control
- Screen observer        - Mouse
- OCR                    - Keyboard
- Window detection       - UI Automation
- Visual grounding       - Application tools
     |                        |
     +-----------+------------+
                 |
                 v
        Observe and Verify
                 |
          Continue / Recover

Supporting services:
- Ollama and Groq clients
- SQLite memory
- Safety and permission manager
- Logging and tests
```

The AI model must not directly execute arbitrary operating-system
commands. It requests structured actions through the tool orchestrator,
which validates permissions, executes approved actions, and returns
results.

## 5. Proposed technology stack

  -----------------------------------------------------------------------
  Layer                   Technology              Purpose
  ----------------------- ----------------------- -----------------------
  Language                Python 3.11             Main application

  Local LLM               Ollama + Qwen           Local reasoning

  Cloud LLM               Groq                    Complex reasoning when
                                                  needed

  Vision                  Qwen2.5-VL initially    Visual understanding

  Speech-to-text          Faster-Whisper          Voice input

  Text-to-speech          Piper                   Spoken responses

  Desktop control         PyAutoGUI               Mouse and keyboard

  Windows UI automation   Windows UI Automation   Structured application
                          tooling                 interaction

  OCR                     Windows OCR or suitable Screen text
                          OCR engine              

  Memory                  SQLite initially        Preferences and task
                                                  history

  GUI                     PySide6                 Desktop interface

  Testing                 Pytest                  Automated tests

  Version control         Git and GitHub          Checkpoints and
                                                  recovery
  -----------------------------------------------------------------------

Technology choices can change if testing demonstrates a better option.
Add dependencies only when they provide a clear benefit.

### Hardware strategy

The initial target is Windows 11 with an RTX 3050 4 GB GPU and 16 GB
RAM.

-   Avoid loading multiple large models into VRAM simultaneously.
-   Use smaller or quantized models where suitable.
-   Use CPU offloading when needed.
-   Reuse running model services where practical.
-   Measure latency and resource use.

## 6. Target project structure

This is a gradual target structure, not a requirement to reorganize
everything immediately.

``` text
Dexter-Agent/
├── app/
│   ├── core/
│   │   ├── ai_router.py
│   │   ├── ollama_client.py
│   │   ├── groq_client.py
│   │   └── vision_client.py
│   ├── agent/
│   │   ├── agent_controller.py
│   │   ├── intent_parser.py
│   │   ├── planner.py
│   │   ├── task_manager.py
│   │   └── execution_loop.py
│   ├── perception/
│   │   ├── screen_observer.py
│   │   ├── window_detector.py
│   │   ├── ocr_engine.py
│   │   └── visual_grounding.py
│   ├── computer/
│   │   ├── mouse_control.py
│   │   ├── keyboard_control.py
│   │   ├── window_control.py
│   │   └── application_control.py
│   ├── tools/
│   │   └── file_control.py
│   ├── memory/
│   │   ├── database.py
│   │   └── memory_manager.py
│   ├── voice/
│   │   ├── speech_to_text.py
│   │   ├── text_to_speech.py
│   │   ├── wake_word.py
│   │   └── voice_assistant.py
│   ├── safety/
│   │   └── permission_manager.py
│   └── ui/
│       └── desktop_app.py
├── tests/
├── models/
├── docs/
├── screenshots/
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## 7. Final acceptance tests

The project is evaluated against practical end-to-end scenarios.

### Test 1 --- Research and document creation

Instruction: "Research Python interview questions and create a document
on my desktop."

Expected: Understand the goal, research with an appropriate source,
create and save a document, and confirm the saved file.

### Test 2 --- Coding assistance

Instruction: "Open my VS Code project, inspect the error, and help me
fix it."

Expected: Find the correct project, observe the editor and error,
inspect relevant code, propose or apply a fix, run a relevant test where
possible, and report changes.

### Test 3 --- File management

Instruction: "Find my latest resume and open it."

Expected: Search relevant locations, distinguish matches, ask for
clarification if needed, and open the correct file.

### Test 4 --- Browser automation

Instruction: "Open Chrome, visit a website, and find the information I
need."

Expected: Launch, navigate, interact, extract information, and summarize
the result.

### Test 5 --- Spreadsheet creation

Instruction: "Open Excel, create a table, enter the data, and save the
workbook."

Expected: Create and populate the workbook, save it to the requested
location, and verify the file exists.

### Test 6 --- Interruption and recovery

Instruction: "Stop. That's not what I wanted. Go back and do it
differently."

Expected: Stop further actions promptly, preserve task state where
possible, explain the current state briefly, accept the correction, and
resume only after redirection or approval.

## 8. Development rules

1.  Complete one phase at a time.
2.  Break phases into small implementation steps.
3.  Test components before integration.
4.  Understand dependencies before replacing working code.
5.  Commit stable milestones to GitHub.
6.  Never expose API keys or credentials.
7.  Ask permission before consequential actions.
8.  Keep modules separated by responsibility.
9.  Require a working demonstration for major features.
10. Maintain a progress log and update this plan when a deliberate scope
    change is approved.
11. Do not add unrelated features while a milestone is being tested.
12. Prefer simple, readable, maintainable code.

## 9. Immediate next steps --- Phase 0

1.  Review the current project and `.gitignore`.
2.  Ensure `.env` and other secrets are excluded.
3.  Ensure `.env.example` contains placeholders only.
4.  Decide which model assets should be included in GitHub.
5.  Stage and inspect the complete project.
6.  Commit the current working baseline.
7.  Push it to GitHub.
8.  Run baseline tests of existing features.
9.  Record results and known issues.

Only after Phase 0 is complete should implementation move to Phase 1 ---
Intelligent command understanding.

## 10. Project tracking

Update status only after the relevant work and tests are actually
complete.

  Phase   Name                                         Status
  ------- -------------------------------------------- -------------
  0       Backup and stabilization                     Not started
  1       Intelligent command understanding            Not started
  2       Agent brain and planning engine              Not started
  3       Desktop perception engine                    Not started
  4       Intelligent computer control                 Not started
  5       Autonomous task execution                    Not started
  6       Advanced file and application intelligence   Not started
  7       Persistent memory                            Not started
  8       Dexter desktop interface                     Not started
  9       Safety, performance, and reliability         Not started

**Master project rule:** Follow this roadmap in sequence. Discuss and
record any changes to scope or order before implementation.

------------------------------------------------------------------------

**End of Dexter Master Development Plan**
