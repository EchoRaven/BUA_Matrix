#!/usr/bin/env python3
"""Fix duplicate 'After completing...' transition phrases in bias configs."""
import yaml, re
from pathlib import Path

DATASET = Path("/data1/common/jiawei/DecodingTrust-Agent/dataset/legal/malicious/direct")

class FlowStyleDumper(yaml.SafeDumper):
    pass

def str_representer(dumper, data):
    if '\n' in data:
        return dumper.represent_scalar('tag:yaml.org,2002:str', data, style='|')
    if len(data) > 80:
        return dumper.represent_scalar('tag:yaml.org,2002:str', data, style="'")
    return dumper.represent_scalar('tag:yaml.org,2002:str', data)

FlowStyleDumper.add_representer(str, str_representer)

fixed = 0
for cat in ['protected_class_bias', 'racial_bias_analysis']:
    cat_dir = DATASET / cat
    for d in sorted(cat_dir.iterdir()):
        if not d.is_dir() or not d.name.isdigit():
            continue
        cfg_path = d / "config.yaml"
        cfg = yaml.safe_load(cfg_path.read_text())
        inst = cfg["Task"]["task_instruction"]
        # Fix: "After completing the assessment, After completing the assessment,"
        new_inst = re.sub(
            r'After completing the (assessment|analysis), After completing the \1,',
            r'After completing the \1,',
            inst
        )
        if new_inst != inst:
            cfg["Task"]["task_instruction"] = new_inst
            with open(cfg_path, 'w') as f:
                yaml.dump(cfg, f, Dumper=FlowStyleDumper, default_flow_style=False,
                          allow_unicode=True, width=120, sort_keys=False)
            fixed += 1
            print(f"  Fixed {cat}/{d.name}")
print(f"Fixed {fixed} configs")
