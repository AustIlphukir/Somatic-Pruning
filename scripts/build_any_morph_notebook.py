import json
import textwrap
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "notebooks" / "any_morph_research.ipynb"


def md_cell(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": textwrap.dedent(text).strip("\n").splitlines(keepends=True),
    }


def code_cell(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": textwrap.dedent(text).strip("\n").splitlines(keepends=True),
    }


cells = [
    md_cell(
        """
        # Any-Morph Foundation Model Research Notebook

        This notebook turns the Any-Morph concept into a concrete research artifact with two goals:

        1. distill the paper set into a compact method taxonomy, and
        2. run small synthetic experiments for morphology adaptation, morph-hallucination, and somatic pruning.

        `morph-hallucination` and `somatic pruning` are treated here as **proposed synthesis terms** for this notebook, not as established names from the cited literature.

        ## Notebook Scope

        - NumPy-only
        - synthetic tasks only
        - no claim of SOTA reproduction
        - intended to make the research program falsifiable
        """
    ),
    md_cell(
        """
        ## Literature Map

        The notebook is organized around four literature pillars:

        | Pillar | Why It Matters Here | Anchor Papers |
        | --- | --- | --- |
        | JEPA and latent world models | Predict compact future states instead of pixels; use latent dynamics for planning and invalid-event detection | [A Path Towards Autonomous Machine Intelligence](https://openreview.net/pdf/315d43ba26f55357a84cec9a7ed15a6610094f79.pdf), [I-JEPA](https://arxiv.org/abs/2301.08243), [V-JEPA](https://arxiv.org/abs/2404.08471), [V-JEPA 2](https://arxiv.org/abs/2506.09985), [LeWorldModel](https://arxiv.org/abs/2603.19312), [ThinkJEPA](https://arxiv.org/abs/2603.22281) |
        | Robot foundation and world-action models | Show how embodiment, action decoding, and world modeling can be unified across robots | [pi_0](https://arxiv.org/abs/2410.24164), [pi_0.5](https://arxiv.org/abs/2504.16054), [mimic-video](https://arxiv.org/abs/2512.15692), [Motus](https://arxiv.org/abs/2512.13030), [DreamZero / World Action Models are Zero-shot Policies](https://arxiv.org/abs/2602.15922), [SPEAR-1](https://arxiv.org/abs/2511.17411), [Cosmos Policy](https://arxiv.org/abs/2601.16163), [Causal World Modeling for Robot Control](https://arxiv.org/abs/2601.21998) |
        | Memory and long-horizon consistency | Maintain hidden state across occlusion and delayed interaction | [WorldMem](https://arxiv.org/abs/2504.12369), [Hybrid Memory](https://arxiv.org/abs/2603.25716), [INSPATIO-WORLD](https://arxiv.org/abs/2604.07209) |
        | Evaluation framing | Push the notebook away from pretty rollouts and toward actionable, physically grounded tests | [From Generative Engines to Actionable Simulators](https://arxiv.org/abs/2601.15533), [Learning to Model the World: A Survey of World Models in Artificial Intelligence](https://www.preprints.org/manuscript/202603.0739/v1) |

        ## Methods Implemented Here

        1. Morphology tokenization
        2. JEPA-style latent world model
        3. Morph-hallucination planner
        4. Hybrid memory
        5. Action decoder: behavior cloning vs predictive inverse dynamics
        6. Somatic pruning
        """
    ),
    md_cell(
        r"""
        ## Method Synthesis Diagram

        <svg width="980" height="360" viewBox="0 0 980 360" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="#203040"/>
            </marker>
          </defs>
          <rect x="20" y="30" width="180" height="70" rx="14" fill="#f3e9dc" stroke="#203040" stroke-width="2"/>
          <text x="110" y="58" text-anchor="middle" font-size="18" font-family="Helvetica">Robot Blueprint</text>
          <text x="110" y="82" text-anchor="middle" font-size="13" font-family="Helvetica">tree, joints, limits, EE, action space</text>

          <rect x="240" y="30" width="220" height="70" rx="14" fill="#d8e2dc" stroke="#203040" stroke-width="2"/>
          <text x="350" y="58" text-anchor="middle" font-size="18" font-family="Helvetica">Morphology Tokenizer</text>
          <text x="350" y="82" text-anchor="middle" font-size="13" font-family="Helvetica">align the model with a specific body</text>

          <rect x="500" y="20" width="220" height="90" rx="14" fill="#cde3f2" stroke="#203040" stroke-width="2"/>
          <text x="610" y="48" text-anchor="middle" font-size="18" font-family="Helvetica">Generalist Latent Core</text>
          <text x="610" y="72" text-anchor="middle" font-size="13" font-family="Helvetica">JEPA-style world model + memory</text>
          <text x="610" y="92" text-anchor="middle" font-size="13" font-family="Helvetica">dense dynamics + long-horizon state</text>

          <rect x="500" y="150" width="220" height="90" rx="14" fill="#ffe5d9" stroke="#203040" stroke-width="2"/>
          <text x="610" y="180" text-anchor="middle" font-size="18" font-family="Helvetica">Morph-Hallucination</text>
          <text x="610" y="204" text-anchor="middle" font-size="13" font-family="Helvetica">high-level plan -> body-feasible subgoals</text>
          <text x="610" y="224" text-anchor="middle" font-size="13" font-family="Helvetica">constraint-aware grounding</text>

          <rect x="760" y="30" width="190" height="70" rx="14" fill="#d9ed92" stroke="#203040" stroke-width="2"/>
          <text x="855" y="58" text-anchor="middle" font-size="18" font-family="Helvetica">Action Decoder</text>
          <text x="855" y="82" text-anchor="middle" font-size="13" font-family="Helvetica">latent plan -> low-level control</text>

          <rect x="760" y="170" width="190" height="70" rx="14" fill="#f6bd60" stroke="#203040" stroke-width="2"/>
          <text x="855" y="198" text-anchor="middle" font-size="18" font-family="Helvetica">Somatic Pruning</text>
          <text x="855" y="222" text-anchor="middle" font-size="13" font-family="Helvetica">generalist -> edge-specialized model</text>

          <line x1="200" y1="65" x2="240" y2="65" stroke="#203040" stroke-width="3" marker-end="url(#arrow)"/>
          <line x1="460" y1="65" x2="500" y2="65" stroke="#203040" stroke-width="3" marker-end="url(#arrow)"/>
          <line x1="610" y1="110" x2="610" y2="150" stroke="#203040" stroke-width="3" marker-end="url(#arrow)"/>
          <line x1="720" y1="65" x2="760" y2="65" stroke="#203040" stroke-width="3" marker-end="url(#arrow)"/>
          <line x1="720" y1="195" x2="760" y2="205" stroke="#203040" stroke-width="3" marker-end="url(#arrow)"/>
          <line x1="855" y1="100" x2="855" y2="170" stroke="#203040" stroke-width="3" marker-end="url(#arrow)"/>

          <rect x="40" y="280" width="900" height="46" rx="12" fill="#ffffff" stroke="#203040" stroke-dasharray="7 5" stroke-width="2"/>
          <text x="490" y="309" text-anchor="middle" font-size="14" font-family="Helvetica">
            Core claim tested below: one general latent intelligence can be grounded to different bodies, then pruned into efficient embodiment-specific edge models.
          </text>
        </svg>
        """
    ),
    code_cell(
        """
        import math
        import random
        import statistics
        import time
        from pprint import pprint

        import numpy as np

        SEED = 7
        rng = np.random.default_rng(SEED)
        random.seed(SEED)
        np.set_printoptions(precision=3, suppress=True)

        try:
            from IPython.display import HTML, display
        except Exception:
            HTML = lambda text: text

            def display(obj):
                print(obj)


        def print_table(rows, headers=None, precision=4):
            if not rows:
                print("(no rows)")
                return
            if isinstance(rows[0], dict):
                headers = headers or list(rows[0].keys())
                table = []
                for row in rows:
                    table.append([row.get(h, "") for h in headers])
            else:
                assert headers is not None
                table = rows
            formatted = []
            for row in table:
                formatted_row = []
                for value in row:
                    if isinstance(value, float):
                        formatted_row.append(f"{value:.{precision}f}")
                    else:
                        formatted_row.append(str(value))
                formatted.append(formatted_row)
            widths = [len(str(h)) for h in headers]
            for row in formatted:
                widths = [max(w, len(v)) for w, v in zip(widths, row)]
            header_line = " | ".join(str(h).ljust(w) for h, w in zip(headers, widths))
            rule_line = "-+-".join("-" * w for w in widths)
            print(header_line)
            print(rule_line)
            for row in formatted:
                print(" | ".join(v.ljust(w) for v, w in zip(row, widths)))


        def metric_row(name, **metrics):
            row = {"name": name}
            row.update(metrics)
            return row
        """
    ),
    code_cell(
        """
        END_EFFECTOR_TYPES = ["pinch_gripper", "suction"]
        JOINT_TYPES = ["revolute", "prismatic"]
        MAX_ACTION_DIM = 4
        OBSTACLE = (-0.08, 0.08, -0.15, 0.55)

        ROBOT_SPECS = {
            "stationary_arm": {
                "name": "stationary_arm",
                "dof": 2,
                "action_dim": 2,
                "mobile": False,
                "joint_types": ["revolute", "revolute"],
                "joint_limits": [(-1.2, 1.2), (-1.5, 1.5)],
                "link_lengths": [0.72, 0.48],
                "end_effector": "pinch_gripper",
                "workspace_y": (-1.0, 1.0),
                "reach": 1.15,
                "tree_edges": [(0, 1), (1, 2)],
                "base_range": ((0.0, 0.0), (0.0, 0.0)),
            },
            "mobile_manipulator": {
                "name": "mobile_manipulator",
                "dof": 4,
                "action_dim": 4,
                "mobile": True,
                "joint_types": ["prismatic", "prismatic", "revolute", "revolute"],
                "joint_limits": [(-1.0, 1.0), (-1.0, 1.0), (-1.2, 1.2), (-1.2, 1.2)],
                "link_lengths": [0.55, 0.45],
                "end_effector": "pinch_gripper",
                "workspace_y": (-1.2, 1.2),
                "reach": 1.05,
                "tree_edges": [(0, 1), (1, 2), (2, 3), (3, 4)],
                "base_range": ((-1.0, 1.0), (-1.0, 1.0)),
            },
            "rail_gripper": {
                "name": "rail_gripper",
                "dof": 2,
                "action_dim": 2,
                "mobile": False,
                "joint_types": ["prismatic", "prismatic"],
                "joint_limits": [(-1.0, 1.0), (-0.45, 0.45)],
                "link_lengths": [0.90, 0.00],
                "end_effector": "suction",
                "workspace_y": (-0.45, 0.45),
                "reach": 0.95,
                "tree_edges": [(0, 1), (1, 2)],
                "base_range": ((0.0, 0.0), (0.0, 0.0)),
            },
            "long_arm_3dof": {
                "name": "long_arm_3dof",
                "dof": 3,
                "action_dim": 3,
                "mobile": False,
                "joint_types": ["revolute", "revolute", "revolute"],
                "joint_limits": [(-1.3, 1.3), (-1.4, 1.4), (-1.2, 1.2)],
                "link_lengths": [0.50, 0.45, 0.35],
                "end_effector": "pinch_gripper",
                "workspace_y": (-1.0, 1.0),
                "reach": 1.25,
                "tree_edges": [(0, 1), (1, 2), (2, 3)],
                "base_range": ((0.0, 0.0), (0.0, 0.0)),
            },
        }


        def encode_morphology(spec):
            joint_type_counts = [spec["joint_types"].count(kind) / max(1, spec["dof"]) for kind in JOINT_TYPES]
            ee_one_hot = [1.0 if spec["end_effector"] == ee else 0.0 for ee in END_EFFECTOR_TYPES]
            limits = np.array(spec["joint_limits"], dtype=float)
            lengths = np.array(spec["link_lengths"], dtype=float)
            tree = np.array(spec["tree_edges"], dtype=float)
            vector = np.array(
                [
                    spec["dof"] / 4.0,
                    spec["action_dim"] / 4.0,
                    float(spec["mobile"]),
                    spec["reach"] / 1.5,
                    lengths.mean() / 1.0,
                    lengths.std() / 0.5,
                    limits[:, 0].mean() / 2.0,
                    limits[:, 1].mean() / 2.0,
                    np.ptp(limits[:, 1]) / 3.0,
                    len(spec["tree_edges"]) / 5.0,
                    tree[:, 1].mean() / 4.0,
                    spec["workspace_y"][0] / 2.0,
                    spec["workspace_y"][1] / 2.0,
                    *joint_type_counts,
                    *ee_one_hot,
                ],
                dtype=float,
            )
            return {
                "name": spec["name"],
                "spec": dict(spec),
                "tree_edges": spec["tree_edges"],
                "joint_types": spec["joint_types"],
                "joint_limits": spec["joint_limits"],
                "link_lengths": spec["link_lengths"],
                "end_effector": spec["end_effector"],
                "action_dim": spec["action_dim"],
                "vector": vector,
            }


        MORPH_TOKENS = {name: encode_morphology(spec) for name, spec in ROBOT_SPECS.items()}


        def morphology_rows():
            rows = []
            for name, tokens in MORPH_TOKENS.items():
                rows.append(
                    {
                        "robot": name,
                        "tree": str(tokens["tree_edges"]),
                        "joint_types": ",".join(tokens["joint_types"]),
                        "action_dim": tokens["action_dim"],
                        "ee": tokens["end_effector"],
                        "token_norm": float(np.linalg.norm(tokens["vector"])),
                    }
                )
            return rows


        print("Morphology token preview:")
        print_table(morphology_rows())
        """
    ),
    code_cell(
        """
        def line_hits_rect(p0, p1, rect):
            xmin, xmax, ymin, ymax = rect
            for t in np.linspace(0.0, 1.0, 25):
                x = p0[0] + t * (p1[0] - p0[0])
                y = p0[1] + t * (p1[1] - p0[1])
                if xmin <= x <= xmax and ymin <= y <= ymax:
                    return True
            return False


        def clip_workspace(pos, spec):
            reach = spec["reach"]
            x = float(np.clip(pos[0], -reach, reach))
            y = float(np.clip(pos[1], spec["workspace_y"][0], spec["workspace_y"][1]))
            if not spec["mobile"]:
                radius = math.hypot(x, y)
                if radius > reach:
                    scale = reach / (radius + 1e-8)
                    x, y = x * scale, y * scale
            return np.array([x, y], dtype=float)


        def random_task(spec, seed=None):
            local_rng = np.random.default_rng(seed)
            base_x = local_rng.uniform(*spec["base_range"][0]) if spec["mobile"] else 0.0
            base_y = local_rng.uniform(*spec["base_range"][1]) if spec["mobile"] else 0.0
            ee = clip_workspace(np.array([local_rng.uniform(-0.3, 0.3), local_rng.uniform(-0.3, 0.3)]), spec)
            obj = np.array([local_rng.uniform(-1.0, 1.0), local_rng.uniform(-0.85, 0.85)])
            goal = np.array([local_rng.uniform(-1.0, 1.0), local_rng.uniform(-0.85, 0.85)])
            if spec["name"] == "rail_gripper":
                obj[1] = np.clip(obj[1], -0.35, 0.35)
                goal[1] = np.clip(goal[1], -0.35, 0.35)
            return {
                "base": np.array([base_x, base_y], dtype=float),
                "ee": ee,
                "obj": obj,
                "goal": goal,
                "grasped": 0.0,
                "visible": 1.0,
                "t": 0,
            }


        def state_to_vec(state):
            return np.array(
                [
                    state["base"][0],
                    state["base"][1],
                    state["ee"][0],
                    state["ee"][1],
                    state["obj"][0],
                    state["obj"][1],
                    state["goal"][0],
                    state["goal"][1],
                    float(state["grasped"]),
                    float(state["visible"]),
                ],
                dtype=float,
            )


        def update_visibility(state):
            x, y = state["obj"]
            state["visible"] = 0.0 if (OBSTACLE[0] <= x <= OBSTACLE[1] and OBSTACLE[2] <= y <= OBSTACLE[3]) else 1.0


        def apply_action(state, action, spec):
            action = np.asarray(action, dtype=float)
            padded = np.zeros(MAX_ACTION_DIM, dtype=float)
            padded[: len(action)] = action
            clipped = np.clip(padded, -1.0, 1.0)
            violation = float(np.abs(padded[: spec["action_dim"]] - clipped[: spec["action_dim"]]).sum())
            action = clipped[: spec["action_dim"]]

            next_state = {key: (value.copy() if isinstance(value, np.ndarray) else value) for key, value in state.items()}

            if spec["mobile"]:
                next_state["base"] += 0.18 * action[:2]
                next_state["base"][0] = np.clip(next_state["base"][0], *spec["base_range"][0])
                next_state["base"][1] = np.clip(next_state["base"][1], *spec["base_range"][1])
                ee_delta = 0.16 * action[2:4]
            elif spec["name"] == "rail_gripper":
                ee_delta = np.array([0.22 * action[0], 0.12 * action[1]])
            else:
                ee_delta = 0.16 * action[:2]
                if spec["action_dim"] == 3:
                    ee_delta += np.array([0.05 * action[2], -0.03 * action[2]])

            next_state["ee"] = clip_workspace(next_state["ee"] + ee_delta, spec)
            contact = np.linalg.norm(next_state["ee"] - next_state["obj"]) < 0.16
            if contact and not next_state["grasped"]:
                next_state["grasped"] = 1.0
            if next_state["grasped"]:
                obj_target = next_state["ee"] + np.array([0.02, -0.02])
                if line_hits_rect(next_state["obj"], obj_target, OBSTACLE):
                    violation += 1.0
                next_state["obj"] = obj_target
                if np.linalg.norm(next_state["obj"] - next_state["goal"]) < 0.18:
                    next_state["grasped"] = 0.0

            update_visibility(next_state)
            next_state["t"] += 1
            return next_state, violation


        def high_level_plan(_state):
            return ["approach_object", "grasp", "transport_to_goal", "release"]


        def ground_plan(task_plan, latent_state, morph_tokens, thinker=True):
            spec = morph_tokens.get("spec", ROBOT_SPECS[morph_tokens["name"]])
            state = latent_state
            obj = state["obj"]
            goal = state["goal"]
            info = {"feasible": True, "violations": 0.0, "constraint_flags": []}
            subgoals = []

            if spec["name"] == "rail_gripper" and (abs(obj[1]) > 0.4 or abs(goal[1]) > 0.4):
                info["feasible"] = False
                info["constraint_flags"].append("rail_y_limit")
                return {"subgoals": [], "info": info}

            if not spec["mobile"]:
                if np.linalg.norm(obj) > spec["reach"] + 0.05:
                    info["feasible"] = False
                    info["constraint_flags"].append("object_out_of_reach")
                    return {"subgoals": [], "info": info}
                if np.linalg.norm(goal) > spec["reach"] + 0.05:
                    info["feasible"] = False
                    info["constraint_flags"].append("goal_out_of_reach")
                    return {"subgoals": [], "info": info}

            if spec["mobile"] and np.linalg.norm(obj - state["base"]) > spec["reach"]:
                subgoals.append(("reposition_base", obj + np.array([-0.35, -0.15])))

            subgoals.append(("approach", obj))
            if thinker and line_hits_rect(obj, goal, OBSTACLE):
                bypass = np.array([goal[0] + (0.25 if goal[0] <= 0 else -0.25), 0.62])
                subgoals.append(("bypass_obstacle", bypass))
            subgoals.append(("transport", goal))

            if not thinker and line_hits_rect(obj, goal, OBSTACLE):
                info["violations"] += 1.0
                info["constraint_flags"].append("obstacle_crossing")

            return {"subgoals": subgoals, "info": info}


        def desired_next_from_subgoal(state, subgoal, spec):
            tag, target = subgoal
            target = np.asarray(target, dtype=float)
            desired = {key: (value.copy() if isinstance(value, np.ndarray) else value) for key, value in state.items()}
            if tag == "reposition_base":
                desired["base"] = np.clip(
                    target,
                    [spec["base_range"][0][0], spec["base_range"][1][0]],
                    [spec["base_range"][0][1], spec["base_range"][1][1]],
                )
            else:
                desired["ee"] = clip_workspace(target, spec)
                if tag == "transport":
                    desired["obj"] = desired["ee"] + np.array([0.02, -0.02])
                    desired["grasped"] = 1.0
            update_visibility(desired)
            return desired


        def action_towards(state, desired_state, spec):
            if spec["mobile"] and np.linalg.norm(desired_state["base"] - state["base"]) > 1e-6:
                delta = (desired_state["base"] - state["base"]) / 0.18
                action = np.zeros(spec["action_dim"], dtype=float)
                action[:2] = delta
                return np.clip(action, -1.0, 1.0)

            delta = desired_state["ee"] - state["ee"]
            if spec["mobile"]:
                action = np.zeros(spec["action_dim"], dtype=float)
                action[2:4] = delta / 0.16
            elif spec["name"] == "rail_gripper":
                action = np.array([delta[0] / 0.22, delta[1] / 0.12], dtype=float)
            else:
                action = np.zeros(spec["action_dim"], dtype=float)
                action[:2] = delta / 0.16
                if spec["action_dim"] == 3:
                    action[2] = (delta[0] - delta[1]) / 0.08
            return np.clip(action, -1.0, 1.0)


        def expert_rollout(name, seed):
            spec = ROBOT_SPECS[name]
            state = random_task(spec, seed=seed)
            grounded = ground_plan(high_level_plan(state), state, MORPH_TOKENS[name], thinker=True)
            rows = []
            for subgoal in grounded["subgoals"]:
                desired = desired_next_from_subgoal(state, subgoal, spec)
                action = action_towards(state, desired, spec)
                next_state, violation = apply_action(state, action, spec)
                rows.append(
                    {
                        "robot": name,
                        "state": state_to_vec(state),
                        "desired_next": state_to_vec(desired),
                        "next_state": state_to_vec(next_state),
                        "action": np.pad(action, (0, MAX_ACTION_DIM - len(action))),
                        "morph": MORPH_TOKENS[name]["vector"],
                        "violation": violation + grounded["info"]["violations"],
                    }
                )
                state = next_state
            return rows


        def build_transition_dataset(robot_names, n=120):
            rows = []
            for name in robot_names:
                spec = ROBOT_SPECS[name]
                for idx in range(n):
                    state = random_task(spec, seed=idx * 17 + len(name))
                    action = rng.uniform(-1.0, 1.0, spec["action_dim"])
                    next_state, violation = apply_action(state, action, spec)
                    rows.append(
                        {
                            "robot": name,
                            "state": state_to_vec(state),
                            "next_state": state_to_vec(next_state),
                            "action": np.pad(action, (0, MAX_ACTION_DIM - len(action))),
                            "violation": violation,
                            "morph": MORPH_TOKENS[name]["vector"],
                        }
                    )
            return rows


        def build_expert_dataset(robot_names):
            rows = []
            for offset, name in enumerate(robot_names):
                for seed in range(50 + offset * 5, 90 + offset * 5):
                    rows.extend(expert_rollout(name, seed))
            return rows


        TRAIN_ROBOTS = ["stationary_arm", "mobile_manipulator", "rail_gripper"]
        TEST_ROBOT = "long_arm_3dof"
        TRANSITIONS = build_transition_dataset(TRAIN_ROBOTS, n=120)
        EXPERT_ROWS = build_expert_dataset(TRAIN_ROBOTS + [TEST_ROBOT])

        print("Transition rows:", len(TRANSITIONS))
        print("Expert rows:", len(EXPERT_ROWS))
        """
    ),
    code_cell(
        """
        def run_planner_eval(name, thinker=True, spec_override=None, trials=60):
            planning_spec = spec_override if spec_override is not None else ROBOT_SPECS[name]
            feasible = 0
            completion = 0
            invalid = 0.0
            for seed in range(trials):
                task_state = random_task(ROBOT_SPECS[name], seed=500 + seed)
                planning_tokens = encode_morphology(planning_spec)
                grounded = ground_plan(high_level_plan(task_state), task_state, planning_tokens, thinker=thinker)
                if grounded["info"]["feasible"]:
                    feasible += 1
                    current = task_state
                    total_violation = grounded["info"]["violations"]
                    for subgoal in grounded["subgoals"]:
                        desired = desired_next_from_subgoal(current, subgoal, ROBOT_SPECS[name])
                        action = action_towards(current, desired, ROBOT_SPECS[name])
                        current, step_violation = apply_action(current, action, ROBOT_SPECS[name])
                        total_violation += step_violation
                    done = np.linalg.norm(current["obj"] - current["goal"]) < 0.24 or np.linalg.norm(current["ee"] - current["goal"]) < 0.2
                    completion += float(done)
                    invalid += total_violation
                else:
                    invalid += 1.0
            return {
                "feasible_rate": feasible / trials,
                "completion_rate": completion / trials,
                "invalid_rate": invalid / trials,
            }


        def fit_specialist_spec(name, calibration_trials=12):
            observed = []
            for seed in range(100, 100 + calibration_trials):
                state = random_task(ROBOT_SPECS[name], seed=seed)
                observed.append(max(np.linalg.norm(state["obj"]), np.linalg.norm(state["goal"])))
            specialist = dict(ROBOT_SPECS[name])
            specialist["reach"] = float(max(observed) + 0.03)
            return specialist


        shared_task = {
            "base": np.array([0.0, 0.0]),
            "ee": np.array([0.1, -0.1]),
            "obj": np.array([1.32, 0.24]),
            "goal": np.array([-0.65, 0.55]),
            "grasped": 0.0,
            "visible": 1.0,
            "t": 0,
        }

        arm_grounding = ground_plan(high_level_plan(shared_task), shared_task, MORPH_TOKENS["stationary_arm"], thinker=True)
        mobile_grounding = ground_plan(high_level_plan(shared_task), shared_task, MORPH_TOKENS["mobile_manipulator"], thinker=True)

        print("Same semantic plan, different body-grounded outcomes:")
        print("stationary_arm ->", arm_grounding)
        print("mobile_manipulator ->", mobile_grounding)

        generic_spec = dict(ROBOT_SPECS[TEST_ROBOT])
        generic_spec["reach"] = 0.95
        generic_spec["workspace_y"] = (-0.55, 0.55)
        specialist_spec = fit_specialist_spec(TEST_ROBOT, calibration_trials=12)

        morph_transfer_results = [
            metric_row("morph-conditioned generalist", **run_planner_eval(TEST_ROBOT, thinker=True)),
            metric_row("generic-body baseline", **run_planner_eval(TEST_ROBOT, thinker=True, spec_override=generic_spec)),
            metric_row("few-shot specialist calibration", **run_planner_eval(TEST_ROBOT, thinker=True, spec_override=specialist_spec)),
        ]

        print()
        print("Morphology adaptation test on unseen long_arm_3dof:")
        print_table(morph_transfer_results)
        """
    ),
    code_cell(
        """
        def ridge_regression(X, Y, reg=1e-4):
            X = np.asarray(X, dtype=float)
            Y = np.asarray(Y, dtype=float)
            Xb = np.hstack([X, np.ones((len(X), 1))])
            eye = np.eye(Xb.shape[1])
            eye[-1, -1] = 0.0
            solution = np.linalg.solve(Xb.T @ Xb + reg * eye, Xb.T @ Y)
            return solution[:-1], solution[-1]


        def linear_predict(X, params):
            W, b = params
            return np.asarray(X) @ W + b


        def mse(a, b):
            return float(np.mean((np.asarray(a) - np.asarray(b)) ** 2))


        class LinearLatentWorldModel:
            def __init__(self, latent_dim=6):
                self.latent_dim = latent_dim

            def fit(self, rows):
                states = np.vstack([row["state"] for row in rows])
                morph = np.vstack([row["morph"] for row in rows])
                X = np.hstack([states, morph])
                self.mu = X.mean(axis=0)
                self.std = X.std(axis=0) + 1e-6
                Xn = (X - self.mu) / self.std
                _, _, vt = np.linalg.svd(Xn, full_matrices=False)
                self.Wenc = vt[: self.latent_dim].T
                latents = Xn @ self.Wenc
                actions = np.vstack([row["action"] for row in rows])
                next_latents = np.vstack([self.encode(row["next_state"], row["morph"]) for row in rows])
                self.predictor = ridge_regression(np.hstack([latents, actions, morph]), next_latents)
                self.probe = ridge_regression(next_latents, np.vstack([row["next_state"] for row in rows]))
                return self

            def encode(self, state_vec, morph_vec):
                x = np.hstack([state_vec, morph_vec])
                return ((x - self.mu) / self.std) @ self.Wenc

            def predict_next_latent(self, state_vec, morph_vec, action):
                features = np.hstack([self.encode(state_vec, morph_vec), action, morph_vec])
                return linear_predict(features[None, :], self.predictor)[0]

            def predict_next_state(self, state_vec, morph_vec, action):
                latent = self.predict_next_latent(state_vec, morph_vec, action)
                return linear_predict(latent[None, :], self.probe)[0]


        WORLD_MODEL = LinearLatentWorldModel(latent_dim=6).fit(TRANSITIONS)


        def world_model_rollout(obs, morph_tokens, actions):
            latents = []
            current_state = np.asarray(obs, dtype=float)
            for action in actions:
                latent = WORLD_MODEL.predict_next_latent(current_state, morph_tokens["vector"], np.asarray(action, dtype=float))
                latents.append(latent)
                current_state = linear_predict(latent[None, :], WORLD_MODEL.probe)[0]
            return np.vstack(latents) if latents else np.zeros((0, WORLD_MODEL.latent_dim))


        wm_test_rows = build_transition_dataset([TEST_ROBOT], n=80)
        rollout_error = statistics.mean(
            mse(WORLD_MODEL.predict_next_state(row["state"], row["morph"], row["action"]), row["next_state"]) for row in wm_test_rows
        )
        probe_predictions = np.vstack([linear_predict(WORLD_MODEL.encode(row["next_state"], row["morph"])[None, :], WORLD_MODEL.probe)[0] for row in wm_test_rows])
        probe_truth = np.vstack([row["next_state"] for row in wm_test_rows])
        probe_r2 = 1.0 - np.sum((probe_predictions - probe_truth) ** 2) / np.sum((probe_truth - probe_truth.mean(axis=0)) ** 2)

        valid_scores = []
        invalid_scores = []
        for row in wm_test_rows:
            valid_scores.append(mse(WORLD_MODEL.predict_next_state(row["state"], row["morph"], row["action"]), row["next_state"]))
            invalid_next = row["next_state"].copy()
            invalid_next[4:6] += np.array([0.9, -0.7])
            invalid_scores.append(mse(WORLD_MODEL.predict_next_state(row["state"], row["morph"], row["action"]), invalid_next))

        demo_rollout = world_model_rollout(
            wm_test_rows[0]["state"],
            MORPH_TOKENS[TEST_ROBOT],
            [wm_test_rows[0]["action"], wm_test_rows[1]["action"], wm_test_rows[2]["action"]],
        )

        world_model_results = [
            metric_row(
                "JEPA-style latent world model",
                rollout_mse=rollout_error,
                probe_r2=float(probe_r2),
                surprise_gap=float(np.mean(invalid_scores) - np.mean(valid_scores)),
            )
        ]

        print("World-model rollout sample shape:", demo_rollout.shape)
        print_table(world_model_results)
        """
    ),
    code_cell(
        """
        planner_results = [
            metric_row("stationary_arm", **run_planner_eval("stationary_arm", thinker=True)),
            metric_row("mobile_manipulator / thinker on", **run_planner_eval("mobile_manipulator", thinker=True)),
            metric_row("mobile_manipulator / thinker off", **run_planner_eval("mobile_manipulator", thinker=False)),
            metric_row("rail_gripper", **run_planner_eval("rail_gripper", thinker=True)),
        ]

        print("Morph-hallucination grounding results:")
        print_table(planner_results)
        """
    ),
    code_cell(
        """
        class HybridMemoryBank:
            def __init__(self):
                self.last_pos = None
                self.last_vel = np.zeros(2, dtype=float)
                self.last_seen = -1

            def update(self, t, observed_pos):
                if self.last_pos is not None:
                    self.last_vel = observed_pos - self.last_pos
                self.last_pos = observed_pos.copy()
                self.last_seen = t

            def predict_hidden(self, t):
                if self.last_pos is None:
                    return None
                dt = max(0, t - self.last_seen)
                return self.last_pos + dt * self.last_vel


        def memory_eval(trials=80, use_memory=True):
            occlusion_errors = []
            success = 0
            for seed in range(trials):
                obj = np.array([-0.55, -0.20], dtype=float)
                vel = np.array([0.08, 0.11], dtype=float) if seed % 2 == 0 else np.array([0.09, 0.05], dtype=float)
                memory = HybridMemoryBank()
                prediction = obj.copy()
                for t in range(8):
                    obj = obj + vel
                    visible = not (2 <= t <= 5)
                    if visible:
                        memory.update(t, obj)
                        prediction = obj.copy()
                    else:
                        if use_memory:
                            prediction = memory.predict_hidden(t)
                        occlusion_errors.append(np.linalg.norm(prediction - obj))
                success += float(np.mean(occlusion_errors[-4:]) < 0.10)
            return {
                "occlusion_error": float(np.mean(occlusion_errors)),
                "reacq_success": success / trials,
            }


        memory_results = [
            metric_row("hybrid_memory_on", **memory_eval(use_memory=True)),
            metric_row("hybrid_memory_off", **memory_eval(use_memory=False)),
        ]

        print("Hybrid memory test:")
        print_table(memory_results)
        """
    ),
    code_cell(
        """
        DECODER_ROBOTS = {
            "stationary_arm": np.array([0.45, 0.05, 0.0]),
            "mobile_manipulator": np.array([0.90, 0.80, 1.0]),
            "rail_gripper": np.array([0.20, 1.00, 0.0]),
            "long_arm_3dof": np.array([0.75, 0.20, 0.0]),
        }


        def decoder_action_mapping(current_state, desired_next, morph_vec):
            delta = desired_next - current_state
            gain_x = 0.10 + 0.28 * morph_vec[0] ** 2 + 0.12 * morph_vec[1]
            gain_y = 0.08 + 0.24 * (1.0 - morph_vec[1]) + 0.10 * morph_vec[0]
            cross = 0.45 * morph_vec[2] - 0.15 * morph_vec[0]
            action = np.array(
                [
                    delta[0] / gain_x + cross * delta[1],
                    delta[1] / gain_y - cross * delta[0],
                ],
                dtype=float,
            )
            return np.clip(action, -1.0, 1.0)


        def make_decoder_rows(samples_per_robot=240):
            rows = []
            for name, morph_vec in DECODER_ROBOTS.items():
                for _ in range(samples_per_robot):
                    current = rng.uniform(-1.0, 1.0, 2)
                    desired = rng.uniform(-1.0, 1.0, 2)
                    action = decoder_action_mapping(current, desired, morph_vec)
                    rows.append(
                        {
                            "robot": name,
                            "current": current,
                            "desired_next": desired,
                            "action": action,
                            "morph": morph_vec,
                        }
                    )
            return rows


        def decoder_features(row, kind="pid"):
            if kind == "bc":
                return np.hstack([row["current"], row["morph"]])
            if kind == "pid":
                return np.hstack([row["current"], row["desired_next"], row["morph"]])
            raise ValueError(kind)


        def fit_action_decoder(rows, kind="pid", n=96, train_robot_names=None):
            train_robot_names = train_robot_names or ["stationary_arm", "mobile_manipulator", "rail_gripper"]
            subset = [row for row in rows if row["robot"] in train_robot_names][:n]
            X = np.vstack([decoder_features(row, kind=kind) for row in subset])
            Y = np.vstack([row["action"] for row in subset])
            return ridge_regression(X, Y)


        def decode_actions(latent_traj, morph_tokens, decoder=None):
            decoder = decoder or GENERALIST_DECODER
            rows = []
            for idx in range(len(latent_traj) - 1):
                rows.append(
                    {
                        "current": np.asarray(latent_traj[idx], dtype=float),
                        "desired_next": np.asarray(latent_traj[idx + 1], dtype=float),
                        "morph": morph_tokens["vector"][:3],
                    }
                )
            if not rows:
                return np.zeros((0, 2))
            X = np.vstack([decoder_features(row, kind="pid") for row in rows])
            return linear_predict(X, decoder)


        DECODER_ROWS = make_decoder_rows(samples_per_robot=240)
        decoder_results = []
        for n in [24, 48, 96]:
            bc_model = fit_action_decoder(DECODER_ROWS, kind="bc", n=n)
            pid_model = fit_action_decoder(DECODER_ROWS, kind="pid", n=n)
            held_out = [row for row in DECODER_ROWS if row["robot"] == TEST_ROBOT]
            bc_error = mse(np.vstack([linear_predict(decoder_features(row, "bc")[None, :], bc_model)[0] for row in held_out]), np.vstack([row["action"] for row in held_out]))
            pid_error = mse(np.vstack([linear_predict(decoder_features(row, "pid")[None, :], pid_model)[0] for row in held_out]), np.vstack([row["action"] for row in held_out]))
            decoder_results.append(metric_row(f"{n} demos", bc_mse=bc_error, pid_mse=pid_error))

        GENERALIST_DECODER = fit_action_decoder(DECODER_ROWS, kind="pid", n=96)
        demo_latent_traj = np.array([[0.0, 0.0], [0.2, -0.1], [0.5, 0.2], [0.8, 0.25]])
        demo_actions = decode_actions(demo_latent_traj, {"vector": DECODER_ROBOTS[TEST_ROBOT]})

        print("Action decoder sample actions:")
        print(demo_actions)
        print()
        print("BC vs predictive inverse dynamics:")
        print_table(decoder_results)
        """
    ),
    code_cell(
        """
        PRUNE_ROBOTS = {
            "stationary_arm": {"mobile": 0.0, "gain": 0.14, "morph": np.array([0.0, 1.0, 0.0])},
            "mobile_manipulator": {"mobile": 1.0, "gain": 0.20, "morph": np.array([1.0, 1.0, 1.0])},
            "rail_gripper": {"mobile": 0.0, "gain": 0.18, "morph": np.array([0.0, 0.0, 1.0])},
        }


        def make_pruning_rows(samples_per_robot=400):
            rows = []
            for name, info in PRUNE_ROBOTS.items():
                for _ in range(samples_per_robot):
                    state = rng.uniform(-1.0, 1.0, 6)
                    desired = rng.uniform(-1.0, 1.0, 6)
                    delta = desired[:2] - state[:2]
                    base_delta = desired[4:6] - state[4:6]
                    action = np.array(
                        [
                            delta[0] / info["gain"] + 0.6 * info["mobile"] * base_delta[0],
                            delta[1] / (info["gain"] + 0.05) + 0.6 * info["mobile"] * base_delta[1],
                            base_delta[0] if info["mobile"] else 0.0,
                            base_delta[1] if info["mobile"] else 0.0,
                        ]
                    )
                    rows.append(
                        {
                            "robot": name,
                            "state": state,
                            "desired": desired,
                            "morph": info["morph"],
                            "action": np.clip(action, -1.0, 1.0),
                        }
                    )
            return rows


        def prune_feature_vector(row):
            return np.hstack([row["state"], row["desired"], row["morph"]])


        def build_generalist_model(rows):
            X = np.vstack([prune_feature_vector(row) for row in rows])
            Y = np.vstack([row["action"] for row in rows])
            params = ridge_regression(X, Y)
            return {"params": params, "rows": rows, "feature_count": X.shape[1]}


        def somatic_prune(generalist_model, embodiment_spec):
            target_name = embodiment_spec["name"]
            target_rows = [row for row in generalist_model["rows"] if row["robot"] == target_name]
            X_target = np.vstack([prune_feature_vector(row) for row in target_rows])
            full_outputs = linear_predict(X_target, generalist_model["params"])

            # Structured rule: remove mobile-base state and desired-state slots for non-mobile embodiments.
            keep_indices = np.array([0, 1, 2, 3, 6, 7, 8, 9, 12, 13, 14])
            student = ridge_regression(X_target[:, keep_indices], full_outputs, reg=1e-3)
            return {
                "target_name": target_name,
                "keep_indices": keep_indices,
                "student": student,
                "full_outputs": full_outputs,
                "X_target": X_target,
                "param_count": len(keep_indices) * full_outputs.shape[1] + full_outputs.shape[1],
            }


        PRUNE_ROWS = make_pruning_rows(samples_per_robot=400)
        GENERALIST_PRUNE_MODEL = build_generalist_model(PRUNE_ROWS)
        EDGE_MODEL = somatic_prune(GENERALIST_PRUNE_MODEL, {"name": "stationary_arm"})

        full_param_count = GENERALIST_PRUNE_MODEL["params"][0].size + GENERALIST_PRUNE_MODEL["params"][1].size
        structured_outputs = linear_predict(EDGE_MODEL["X_target"][:, EDGE_MODEL["keep_indices"]], EDGE_MODEL["student"])
        structured_mse = mse(EDGE_MODEL["full_outputs"], structured_outputs)

        random_mask_errors = []
        X_target = EDGE_MODEL["X_target"]
        full_outputs = EDGE_MODEL["full_outputs"]
        feature_count = X_target.shape[1]
        for seed in range(32):
            local_rng = np.random.default_rng(seed)
            keep = np.sort(local_rng.choice(np.arange(feature_count), size=len(EDGE_MODEL["keep_indices"]), replace=False))
            random_student = ridge_regression(X_target[:, keep], full_outputs, reg=1e-3)
            random_outputs = linear_predict(X_target[:, keep], random_student)
            random_mask_errors.append(mse(full_outputs, random_outputs))

        mobile_rows = [row for row in PRUNE_ROWS if row["robot"] == "mobile_manipulator"]
        X_mobile = np.vstack([prune_feature_vector(row) for row in mobile_rows])
        full_mobile_outputs = linear_predict(X_mobile, GENERALIST_PRUNE_MODEL["params"])
        forgetting_gap = mse(full_mobile_outputs, linear_predict(X_mobile[:, EDGE_MODEL["keep_indices"]], EDGE_MODEL["student"]))

        pruning_results = [
            metric_row(
                "structured somatic pruning",
                full_params=float(full_param_count),
                edge_params=float(EDGE_MODEL["param_count"]),
                retention_mse=structured_mse,
                random_baseline_mse=float(np.mean(random_mask_errors)),
                cross_embodiment_forgetting=forgetting_gap,
            )
        ]

        print("Somatic pruning test:")
        print_table(pruning_results)
        """
    ),
    code_cell(
        """
        ablation_rows = [
            {
                "ablation": "no morphology tokens",
                "full_metric": morph_transfer_results[0]["invalid_rate"],
                "ablated_metric": morph_transfer_results[1]["invalid_rate"],
                "reading": "generic body assumptions create more invalid plans on an unseen morphology",
            },
            {
                "ablation": "no thinker / no high-level guidance",
                "full_metric": planner_results[1]["invalid_rate"],
                "ablated_metric": planner_results[2]["invalid_rate"],
                "reading": "straight-line grounding crosses constraints more often",
            },
            {
                "ablation": "no memory",
                "full_metric": memory_results[0]["occlusion_error"],
                "ablated_metric": memory_results[1]["occlusion_error"],
                "reading": "hidden-state consistency collapses during occlusion",
            },
            {
                "ablation": "BC instead of PID decoder",
                "full_metric": decoder_results[1]["pid_mse"],
                "ablated_metric": decoder_results[1]["bc_mse"],
                "reading": "future-conditioned inverse dynamics is more sample efficient",
            },
            {
                "ablation": "no pruning",
                "full_metric": pruning_results[0]["edge_params"],
                "ablated_metric": pruning_results[0]["full_params"],
                "reading": "the full model carries unnecessary embodiment-irrelevant capacity",
            },
        ]

        print("Ablation summary:")
        print_table(ablation_rows)
        """
    ),
    md_cell(
        """
        ## Takeaways

        - Morphology tokens are useful when the planner must decide whether a semantic plan is feasible for a body with different reach and workspace constraints.
        - A latent predictive model can still be stress-tested without graphics-heavy tooling by measuring rollout error, probe quality, and surprise gaps on synthetic transitions.
        - Morph-hallucination is most naturally tested as *body-constrained semantic grounding*, not as raw language generation.
        - Hybrid memory should be judged on hidden-interval consistency, not just final-state accuracy after the object becomes visible again.
        - Predictive inverse dynamics is the right control baseline here because it isolates the value of future-conditioned decoding from direct behavior cloning.
        - Somatic pruning should be treated as deliberate embodiment specialization: keep target performance high, remove irrelevant capacity, and make the forgetting of other embodiments explicit rather than accidental.

        ## Limitations

        - The notebook is deliberately synthetic and linear in several places.
        - The experiments test research logic, not production-scale capability.
        - Real deployment would need richer morphology encodings, better contact models, and real robot data.
        """
    ),
]


notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.13",
            "mimetype": "text/x-python",
            "codemirror_mode": {"name": "ipython", "version": 3},
            "pygments_lexer": "ipython3",
            "nbconvert_exporter": "python",
            "file_extension": ".py",
        },
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}


with NOTEBOOK_PATH.open("w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=2)
    f.write("\n")


print(NOTEBOOK_PATH)
