"""Draw original, simplified architecture illustrations for the student pages."""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {
    'telesign': dict(
        name='TeleSign',
        summary='From camera input to gesture-based robot movement',
        steps=[
            ('Capture gestures', 'Static or wearable', 'RGB camera', 'INPUT'),
            ('Recognize hands', 'MediaPipe landmarks', '+ Random Forests', 'PERCEPTION'),
            ('Map the command', 'Axis, motion speed', '+ gripper state', 'INTENT'),
            ('Move the robot', 'Isaac Sim + RMPFlow', 'ROS 2 robot control', 'ACTION'),
        ],
        footer='Selected ASL-inspired gestures connect human input with robot motion.',
    ),
    'mrtwin': dict(
        name='MRTwin',
        summary='From a spatial target to a connected physical robot',
        steps=[
            ('Move a target', 'Meta Quest Pro', '+ Unity interface', 'SPATIAL INPUT'),
            ('Share its pose', 'ROS 2 carries position', 'and orientation', 'COMMUNICATION'),
            ('Generate motion', 'Isaac Sim digital twin', '+ RMPFlow', 'MOTION PLANNING'),
            ('Act in the workspace', 'Physical UR5e', '+ Robotiq gripper', 'ROBOT CONTROL'),
        ],
        footer='The physical robot and its digital counterpart stay connected.',
        feedback=True,
    ),
}


def draw(project):
    blocks = []
    for i, (title, line1, line2, label) in enumerate(project['steps']):
        x = 30 + i * 295
        blocks.append(f'''
          <g transform="translate({x} 105)" text-anchor="middle">
            <rect width="255" height="175" rx="20" fill="#fff" fill-opacity=".65" stroke="#d2dfe6" stroke-width="1.3"/>
            <text x="127.5" y="27" font-size="11" letter-spacing="1.5" fill="#236c82">0{i+1} / {escape(label)}</text>
            <text x="127.5" y="73" font-size="21" font-weight="600" fill="#172b3c">{escape(title)}</text>
            <text x="127.5" y="109" font-size="16" fill="#526372">{escape(line1)}</text>
            <text x="127.5" y="134" font-size="16" fill="#526372">{escape(line2)}</text>
          </g>''')
        if i < len(project['steps']) - 1:
            blocks.append(f'<path d="M{x+261} 192h24" stroke="#7694a1" stroke-width="2" fill="none" marker-end="url(#arrow)"/>')
    feedback = '<path d="M1042 287v23H157v-23" stroke="#9aafb9" stroke-dasharray="5 5" stroke-width="1.5" fill="none" marker-end="url(#arrow)"/>' if project.get('feedback') else ''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 360" role="img" aria-labelledby="title desc">
      <title id="title">{escape(project['name'])} system architecture</title>
      <desc id="desc">{escape(project['summary'])}. {'; '.join(escape(step[0] + ': ' + step[1] + ' ' + step[2]) for step in project['steps'])}.</desc>
      <defs><marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="m1 1 5 3-5 3" fill="none" stroke="#7694a1" stroke-width="1.5"/></marker></defs>
      <g font-family="Segoe UI,Arial,sans-serif">
        <text x="32" y="43" fill="#172b3c" font-size="26" font-weight="600">{escape(project['name'])} &#183; System architecture</text>
        <text x="32" y="73" fill="#617987" font-size="14">{escape(project['summary'])}</text>
        {''.join(blocks)}{feedback}
        <text x="600" y="346" text-anchor="middle" font-size="16" fill="#526372">{escape(project['footer'])}</text>
      </g>
    </svg>\n'''


if __name__ == '__main__':
    for slug, project in PROJECTS.items():
        target = ROOT / 'img' / 'outcomes' / f'{slug}-architecture.svg'
        target.write_text(draw(project), encoding='utf-8')
        print(f'Updated {target.relative_to(ROOT)}')
