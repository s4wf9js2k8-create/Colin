# Local smoke test

Install Python 3 and Ollama on Windows. Run `ollama pull qwen2.5:3b`. From the repository worker directory run `python -m unittest` and then `python -c "from task_engine import Queue; q=Queue(); print(q.submit('draft', {'prompt':'Suggest three ways to organize a project'})); q.run_once(); print(q.db.execute('SELECT status,result FROM tasks').fetchall())"`.

The draft handler generates text only; it cannot execute model-suggested commands. Firebase synchronization is not implemented yet. Keep Ollama bound to localhost.
