"""Terminal entry point with explicit approval for every research tool call."""
import json
from uuid import uuid4
from langgraph.types import Command
from graph import graph
from utils.callbacks import TerminalCallbackHandler, preview
from agents.researcher_agent import TOOLS


def ask_approval(pending):
    print('\n[APPROVAL REQUIRED]', pending['name'])
    print(json.dumps(pending['args'], indent=2, ensure_ascii=False))
    while True:
        choice = input('[a] Approve  [e] Edit  [r] Reject: ').strip().lower()
        if choice == 'a':
            return {'action': 'approve'}
        if choice == 'r':
            return {'action': 'reject', 'feedback': input('Feedback to researcher: ')}
        if choice == 'e':
            try:
                args = json.loads(input('Enter complete replacement arguments as JSON: '))
                if not isinstance(args, dict):
                    raise ValueError('Expected a JSON object')
                TOOLS[pending['name']].args_schema.model_validate(args)
                return {'action': 'edit', 'args': args}
            except (ValueError, KeyError, TypeError) as exc:
                print('Invalid arguments:', exc)
        else:
            print('Choose a, e or r.')


def run(query):
    config = {'configurable': {'thread_id': str(uuid4())},
              'callbacks': [TerminalCallbackHandler()], 'recursion_limit': 60}
    payload = {'query': query}
    while True:
        for event in graph.stream(payload, config=config, stream_mode='updates'):
            for node, update in event.items():
                if node != '__interrupt__':
                    print(f'[GRAPH] Completed {node}: {preview(list(update) if isinstance(update, dict) else update)}')
        snapshot = graph.get_state(config)
        print('[GRAPH] Next:', ', '.join(snapshot.next) or 'END')
        if not snapshot.interrupts:
            if snapshot.next:
                raise RuntimeError('Graph stopped without an approval interrupt')
            return snapshot.values['final_output']
        pending = snapshot.interrupts[0].value
        payload = Command(resume=ask_approval(pending))


if __name__ == '__main__':
    try:
        query = input('Research topic: ').strip()
        if query:
            print('\nFINAL OUTPUT\n', run(query))
    except (KeyboardInterrupt, EOFError):
        print('\nCancelled. Pending tools were not approved; earlier completed actions remain.')
