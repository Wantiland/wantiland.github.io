---
layout: page
title: Research
permalink: /research/
nav: true
nav_order: 1
---

## Self-evolving language agents

**LEAP Lab, Department of Automation, Tsinghua University** · March 2026–present

Research intern advised by Prof. Gao Huang

- How can a language agent retain and reuse strategies when its past attempts no longer fit in the context window?
- I used SelfOPD to distill those strategies into the agent’s weights. Performance rose in early rounds and then declined. I am designing tests on unseen tasks to determine whether repeated distillation weakens generalization.
- I lead the project, from designing and implementing the experiments to evaluating how performance changes from one round to the next.

## 3D reconstruction of human–object interactions

**GRASP Laboratory, University of Pennsylvania** · July–October 2026

Research intern advised by Prof. Lingjie Liu

- We built WHOLE to reconstruct 3D human motion, scenes, and object poses from monocular video in a single forward pass.
- On BEHAVE, WHOLE reduced median SMPL root position error from 22.3 cm (UniSH) to 9.5 cm and median object scale error from 16.7% (SAM 3D Objects) to 3.5%.
- I led the project, aligned SMPL bodies with scene point clouds, and redesigned the decoder to predict object scale and translation.

## Robot reinforcement learning with flow policies

**IIIS, Tsinghua University** · November 2026–present

Research intern advised by Prof. Mengdi Xu

- I study how to preserve distinct action modes during Flow Policy Optimization (FPO) for robot control.
- I track policy entropy during training to pinpoint when modes collapse and investigate whether explicit entropy regularization can prevent that collapse.
- I initiated the project and lead the experiments. Comparing FPO with other flow-based reinforcement learning methods motivated my focus on entropy.
