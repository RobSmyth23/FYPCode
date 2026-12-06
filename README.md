The project files each have different purposes within the AI Scenario Generation manager. 
The Python application (cybersecurity_scenario_demo.py) provides the interface for entering a players proficiency score, selecting the scenario category, constructing the prompt, communicating with the Qwen2.5:3b model through Ollama 
and saving the generated scenario as a JSON file.

The generation configuration file (generation_config.json) records the model settings, Ollama connection details and proficiency-to-difficulty mapping.
The sender reference data file (sender_reference_data.json) stored trusted and malicious sender information, whihc can be used to help identify legitimate senders and potential malicious senders.
The prompt specification file (prompt_specification.json) documents the instructions and requirements used when generating scenarios, while the JSON schema file (cybersecurity_scenario_schema.json) describes the expected structure and fields of the generated scenario.
The README here explains the files and how to run the application.

Running the Application
1. Check that Python is installed
Open PowerShell and type:

python --version

This checks that Python is installed and ready to use.
2. Check that Ollama is installed
Type:

ollama --version

This checks that Ollama is installed on the computer.
3. Check that the Qwen model is downloaded
Type:

ollama list

Look for qwen2.5:3b in the list. If it is not there, download it by typing:

ollama pull qwen2.5:3b

4. Make sure Ollama is running
Type:

Invoke-RestMethod -Uri "http://localhost:11434/api/tags"

If it does not connect, open the Ollama application and try again.
5. Find the Python application
In PowerShell, go to the folder where the Python file is saved. For example, if it is in Downloads, type:

cd "USERPROFILE\Downloads"

6. Open the application
Type:

python cybersecurity_scenario_demo_updated.py

If that does not work, try:

py cybersecurity_scenario_demo_updated.py

The application should now open in a separate window.

7. Generate a cybersecurity scenario
In the application:
Enter a player proficiency score, such as 65.
Select the phishing email category.
Check the sender reference information displayed.
Click the Generate Scenario button.
The application will send the information to Qwen2.5:3b through Ollama, which will generate a new phishing email scenario.

8. Check the generated scenario
The application will display the prompt sent to the AI and the JSON response it produces. You can look through the generated email, suspicious indicators and explanations.

9. Find the saved file
Once the scenario has been generated, the application will automatically save it as a JSON file in:

Documents\College\FYP\QwenScenarios

10. Open and check the file
Go to the folder and open the newest JSON file. This allows you to check that the scenario has been saved and contains the expected information, including the email, suspicious flags, explanations, player objectives and rewards.

Note: The current application uses the two sender examples built into the Python code. The separate sender_reference_data.json file containing the expanded sender list is not yet connected to the application. 
The application also checks for the main required JSON fields, rather than checking the entire file against the full JSON Schema.
