# Hand review

After composition review, set aside the intended pose and earlier verdict. Inspect the actual image again, panel by panel. Repeat for every new output, even a hair or lettering edit. Use the new candidate_sha256 in hand_qa. Set separate_pass true only after this inspection.

1. Count figures independently. Scan for extra, missing, floating or fused hands and trace contacts between people, clothes and props from both ends. Record the whole-frame finding in scan and its status.
2. Set figure_count and supply one figures entry per character per panel with a unique id and both left and right objects. Use anatomical sides. For an empty scene use zero, an empty list and explain in scan.
3. Enlarge each visible or partial hand with its arm and contact in view. Set enlarged true. Record arm (shoulder through elbow and wrist), orientation (thumb position and palm or knuckle view), digits (visible count, joints and fusion), contact (grip, overlap or free). Infer observed from the drawing before comparing with the arm's side. Use LEFT, RIGHT or UNKNOWN. For a fully concealed or cropped hand use HIDDEN with a reason instead of visible fields. Account for the arm. Never invent hidden fingers.
4. Use status PASS, FAIL or BLOCKED on each hand and the scan. A reversed side or definite defect fails independent QA. Unresolved anatomy, unverified visibility or missing evidence blocks clearance. Inspect the same image again before retrying. No score overrides these checks.

Start with blank observations. Never derive observed from the expected side, mirror entries, or generate PASS from a template. If the drawing leaves the side uncertain, enter UNKNOWN and BLOCKED. Use HIDDEN only for complete concealment, with a concrete reason and no visible-hand fields.

Example of one hand inside a figure

```json
{"right":{"observed":"RIGHT","status":"PASS","enlarged":true,"arm":"Bent elbow to raised cuff","orientation":"Knuckles forward, thumb at viewer left","digits":"Four fingers up and one thumb, joints separate","contact":"Grips sleeve"}}
```
