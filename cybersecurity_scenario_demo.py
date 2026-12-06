import json
import urllib.request
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import datetime
import os

MODEL = "qwen2.5:3b"
OLLAMA_URL = "http://localhost:11434/api/generate"
SAVE_FOLDER = Path.home() / "Documents" / "College" / "FYP" / "QwenScenarios"

# These are the example sender records shown in the Ollama pre-project testing document.
REFERENCE_DATA = {
    "trustedSenders": [
        {
            "senderName": "Alex Morgan",
            "senderEmail": "alex.morgan@northstar-example.com",
            "organisation": "Northstar Services",
            "status": "trusted"
        }
    ],
    "maliciousSenders": [
        {
            "senderName": "Devon Andrews",
            "senderEmail": "alex.morgan232323Hulio@northstarry-security.example",
            "organisation": "Northstar Services",
            "status": "malicious",
            "reason": "Impersonates a trusted organisation using an unapproved domain"
        }
    ]
}

def get_difficulty(score):
    if score <= 39:
        return "easy", 1
    if score <= 59:
        return "easy", 2
    if score <= 74:
        return "medium", 3
    if score <= 89:
        return "hard", 4
    return "hard", 5

def make_prompt(score, category):
    difficulty, flag_count = get_difficulty(score)
    references = json.dumps(REFERENCE_DATA, indent=2)

    return f"""You are a cybersecurity awareness scenario generator for a turn-based educational game.

PLAYER AND DIFFICULTY INPUT
Player proficiency score: {score}%
Scenario category: {category}
Required difficulty: {difficulty}
Required number of suspicious indicators: exactly {flag_count}

Use the proficiency mapping exactly:
0–39% = easy, 1 flag
40–59% = easy, 2 flags
60–74% = medium, 3 flags
75–89% = hard, 4 flags
90–100% = hard, 5 flags

SENDER REFERENCE DATA
Use only the sender records supplied below. Do not invent, modify or combine sender names, email addresses or organisations.

{references}

IMPORTANT SENDER RULES
1. A sender is trusted only when the sender name, email address and organisation match the trusted record.
2. A sender is malicious only when the sender details match the malicious record.
3. The trusted and malicious records use the same sender name and organisation, but different email domains. This is an example of an impersonation attempt. Do not treat the trusted email address as malicious.
4. Do not assume that a sender is malicious simply because the sender appears in the reference data.
5. If you use the malicious sender, explain that the unapproved domain is the reason it is malicious. Do not describe the trusted sender record as malicious.
6. Use the exact sender details from one complete reference record. Never take the name from one record and the email address from another.
7. Do not create a sender or organisation that is not present in the reference data.

SCENARIO REQUIREMENTS
Generate one fictional phishing email scenario for a cybersecurity awareness game.
Include a complete email with sender name, sender email, subject, body and attachments.
Use between 3 and 5 genuine suspicious indicator types only when the required count allows it. The flags array must contain exactly {flag_count} flags.
Allowed flag types: suspicious_link, spoofed_sender, urgency, attachment, grammar.
Allowed email elementId values: senderName, senderEmail, subject, body, attachments.
Each flag must point to the exact email field containing the indicator. Do not flag a link in the subject if it only appears in the body.
Do not invent urgency, spelling mistakes, suspicious links or attachments that are not actually present.
Do not repeat the same indicator.

EDUCATIONAL EXPLANATIONS
For every flag, provide a clear and detailed explanation of:
- What the suspicious feature is.
- Exactly where it appears in the email.
- Why it may indicate phishing.
- What the player should check or do to stay safe.
The overall explanation summary must explain why the email is legitimate or malicious, refer to the actual evidence in the email and explain the role of the sender reference data.
Learning points must be specific to this scenario and useful to a player. Avoid vague statements and do not claim that something is suspicious unless it is visible in the email or supported by the sender reference data.

OUTPUT FORMAT
Return valid JSON only, with no Markdown and no text outside the JSON.
Follow this structure and data types:
{{
  "scenarioId": "string",
  "title": "string",
  "difficulty": "easy, medium or hard",
  "category": "phishing_email",
  "email": {{
    "senderName": "string",
    "senderEmail": "string",
    "subject": "string",
    "body": "string",
    "attachments": [{{"name": "string", "type": "pdf, docx, zip or exe"}}]
  }},
  "flags": [
    {{
      "elementId": "senderName, senderEmail, subject, body or attachments",
      "type": "suspicious_link, spoofed_sender, urgency, attachment or grammar",
      "description": "detailed explanation",
      "severity": 1
    }}
  ],
  "playerObjectives": [{{"id": "string", "description": "string"}}],
  "correctActions": ["report_phishing", "delete_email", "ignore_email"],
  "explanation": {{
    "summary": "detailed educational explanation",
    "learningPoints": ["specific learning point"]
  }},
  "rewards": {{"xp": 10, "coins": 5}}
}}

Return exactly {flag_count} flags. The difficulty must be "{difficulty}".
The category must be "phishing_email".
"""

class Demo:
    def __init__(self, root):
        self.root = root
        root.title("Cybersecurity Scenario Generator")
        root.geometry("940x690")
        root.minsize(760, 560)

        main = ttk.Frame(root, padding=12)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="Cybersecurity Scenario Generator",
                  font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(main, text="Player data and reference records are combined into a prompt for Qwen.",
                  foreground="#555").pack(anchor="w", pady=(2, 10))

        controls = ttk.Frame(main)
        controls.pack(fill="x")

        ttk.Label(controls, text="Player proficiency (%)").grid(row=0, column=0, sticky="w")
        self.score = tk.StringVar(value="65")
        ttk.Entry(controls, textvariable=self.score, width=10).grid(row=1, column=0, sticky="w", padx=(0, 18))

        ttk.Label(controls, text="Scenario category").grid(row=0, column=1, sticky="w")
        self.category = tk.StringVar(value="phishing_email")
        category_box = ttk.Combobox(controls, textvariable=self.category,
                                    values=["phishing_email"], state="readonly", width=22)
        category_box.grid(row=1, column=1, sticky="w")

        self.mapping = tk.StringVar()
        ttk.Label(controls, textvariable=self.mapping, foreground="#176b3a").grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(6, 8))
        self.score.trace_add("write", lambda *_: self.update_mapping())
        self.update_mapping()

        refs = ttk.LabelFrame(main, text="Reference data supplied to Qwen", padding=8)
        refs.pack(fill="x", pady=(0, 8))
        ttk.Label(refs, text="Trusted: Alex Morgan · alex.morgan@northstar-example.com · Northstar Services",
                  wraplength=850).pack(anchor="w")
        ttk.Label(refs, text="Malicious: Alex Morgan · alex.morgan@northstar-security.example · Northstar Services",
                  wraplength=850).pack(anchor="w")
        ttk.Label(refs, text="The two records share a name and organisation but use different email domains.",
                  foreground="#555", wraplength=850).pack(anchor="w", pady=(3, 0))

        ttk.Button(main, text="Generate Scenario", command=self.generate).pack(anchor="w", pady=(0, 8))

        prompt_box = ttk.LabelFrame(main, text="Prompt sent to Qwen", padding=6)
        prompt_box.pack(fill="both", expand=True, pady=(0, 8))
        self.prompt = tk.Text(prompt_box, height=9, wrap="word", font=("Consolas", 8))
        self.prompt.pack(fill="both", expand=True)

        output_box = ttk.LabelFrame(main, text="Generated JSON", padding=6)
        output_box.pack(fill="both", expand=True)
        self.output = tk.Text(output_box, height=11, wrap="none", font=("Consolas", 8))
        self.output.pack(fill="both", expand=True)

        ttk.Label(main, text=f"Save folder: {SAVE_FOLDER}", foreground="#555").pack(anchor="w", pady=(8, 0))

    def update_mapping(self):
        try:
            score = float(self.score.get())
            if not 0 <= score <= 100:
                raise ValueError
            difficulty, count = get_difficulty(score)
            self.mapping.set(f"Difficulty: {difficulty}  |  Required indicators: {count}")
        except ValueError:
            self.mapping.set("Enter a proficiency score from 0 to 100.")

    def generate(self):
        try:
            score = float(self.score.get())
            if not 0 <= score <= 100:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid score", "Enter a proficiency score from 0 to 100.")
            return

        category = self.category.get()
        prompt_text = make_prompt(score, category)
        self.prompt.delete("1.0", "end")
        self.prompt.insert("1.0", prompt_text)
        self.output.delete("1.0", "end")
        self.root.config(cursor="watch")
        self.root.update_idletasks()

        try:
            request_data = {
                "model": MODEL,
                "prompt": prompt_text,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.2}
            }
            request = urllib.request.Request(
                OLLAMA_URL,
                data=json.dumps(request_data).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(request, timeout=180) as response:
                result = json.loads(response.read().decode("utf-8"))

            scenario = json.loads(result["response"])

            required_fields = [
                "scenarioId", "title", "difficulty", "category", "email",
                "flags", "playerObjectives", "correctActions", "explanation", "rewards"
            ]
            missing = [field for field in required_fields if field not in scenario]
            if missing:
                raise ValueError("Missing JSON fields: " + ", ".join(missing))

            self.output.insert("1.0", json.dumps(scenario, indent=2, ensure_ascii=False))

            SAVE_FOLDER.mkdir(parents=True, exist_ok=True)
            filename = "scenario_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".json"
            file_path = SAVE_FOLDER / filename
            with file_path.open("w", encoding="utf-8") as file:
                json.dump(scenario, file, indent=2, ensure_ascii=False)

            messagebox.showinfo("Scenario saved",
                                f"The generated scenario was saved to:\n\n{file_path}")
        except Exception as error:
            messagebox.showerror("Generation failed",
                                 f"Could not generate or save the scenario.\n\n{error}")
        finally:
            self.root.config(cursor="")

if __name__ == "__main__":
    window = tk.Tk()
    Demo(window)
    window.mainloop()
