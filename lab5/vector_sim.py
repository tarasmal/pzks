from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Set, Tuple, Union

from lab2.schedule import FuncStep, OpStep, Step


@dataclass(frozen=True)
class VectorMachineConfig:
    addsub_units: int
    muldiv_units: int
    op_latency: Dict[str, int]


@dataclass(frozen=True)
class ScheduledOp:
    op_id: int
    kind: str
    out: str
    op: str
    args: Tuple[str, ...]
    latency: int
    start: int
    end: int
    unit_label: str


@dataclass(frozen=True)
class SimulationResult:
    t1: int
    tp: int
    speedup: float
    efficiency: float
    scheduled: List[ScheduledOp]


def _is_temp(name: str) -> bool:
    return name.startswith("t") and name[1:].isdigit()


def _flatten_steps(layers: List[List[Step]]) -> List[Step]:
    flat: List[Step] = []
    for layer in layers:
        flat.extend(layer)
    return flat


def _step_out(step: Step) -> str:
    if isinstance(step, OpStep):
        return step.out
    return step.out


def _step_args(step: Step) -> Tuple[str, ...]:
    if isinstance(step, OpStep):
        return (step.a, step.b)
    return (step.a,)


def _step_op(step: Step) -> str:
    if isinstance(step, OpStep):
        return step.op
    return step.func


def _resource_pool_for_op(cfg: VectorMachineConfig, op: str) -> Tuple[str, int]:
    if op in {"+", "-"}:
        return ("ADD/SUB", cfg.addsub_units)
    if op in {"*", "/"}:
        return ("MUL/DIV", cfg.muldiv_units)
    return ("FUNC", 1)


def _latency_for_op(cfg: VectorMachineConfig, op: str) -> int:
    return cfg.op_latency.get(op, 1)


def simulate_vector_machine(layers: List[List[Step]], cfg: VectorMachineConfig) -> SimulationResult:
    steps = _flatten_steps(layers)

    produced_by: Dict[str, int] = {}
    for idx, st in enumerate(steps):
        produced_by[_step_out(st)] = idx

    deps: List[Set[int]] = []
    for idx, st in enumerate(steps):
        d: Set[int] = set()
        for a in _step_args(st):
            if _is_temp(a) and a in produced_by:
                d.add(produced_by[a])
        deps.append(d)

    remaining_deps: List[Set[int]] = [set(d) for d in deps]

    addsub_free: List[str] = [f"ADD{u}" for u in range(cfg.addsub_units)]
    muldiv_free: List[str] = [f"MUL{u}" for u in range(cfg.muldiv_units)]
    func_free: List[str] = ["F0"]

    time = 0
    done: Set[int] = set()
    running: Dict[int, Tuple[int, str]] = {}

    scheduled: List[ScheduledOp] = []

    def free_unit(pool_name: str, unit_label: str) -> None:
        if pool_name == "ADD/SUB":
            addsub_free.append(unit_label)
        elif pool_name == "MUL/DIV":
            muldiv_free.append(unit_label)
        else:
            func_free.append(unit_label)

    def take_unit(pool_name: str) -> Optional[str]:
        if pool_name == "ADD/SUB":
            return addsub_free.pop() if addsub_free else None
        if pool_name == "MUL/DIV":
            return muldiv_free.pop() if muldiv_free else None
        return func_free.pop() if func_free else None

    total_ops = len(steps)
    if total_ops == 0:
        return SimulationResult(t1=0, tp=0, speedup=0.0, efficiency=0.0, scheduled=[])

    t1 = 0
    for st in steps:
        t1 += _latency_for_op(cfg, _step_op(st))

    while len(done) < total_ops:
        finished_now: List[int] = []
        for op_id, (end_t, unit_label) in running.items():
            if end_t <= time:
                finished_now.append(op_id)

        for op_id in finished_now:
            st = steps[op_id]
            op = _step_op(st)
            pool_name, _ = _resource_pool_for_op(cfg, op)
            _, unit_label = running[op_id]
            free_unit(pool_name, unit_label)

            del running[op_id]
            done.add(op_id)

            for j in range(total_ops):
                if op_id in remaining_deps[j]:
                    remaining_deps[j].remove(op_id)

        ready: List[int] = []
        for i in range(total_ops):
            if i in done:
                continue
            if i in running:
                continue
            if len(remaining_deps[i]) == 0:
                ready.append(i)

        started_any = True
        while started_any:
            started_any = False

            for i in list(ready):
                st = steps[i]
                op = _step_op(st)
                pool_name, _ = _resource_pool_for_op(cfg, op)
                unit = take_unit(pool_name)
                if unit is None:
                    continue

                latency = _latency_for_op(cfg, op)
                start_t = time
                end_t = time + latency

                running[i] = (end_t, unit)

                kind = "OP" if isinstance(st, OpStep) else "FUNC"
                out = _step_out(st)
                args = _step_args(st)

                scheduled.append(
                    ScheduledOp(
                        op_id=i,
                        kind=kind,
                        out=out,
                        op=op,
                        args=args,
                        latency=latency,
                        start=start_t,
                        end=end_t,
                        unit_label=f"{pool_name}:{unit}",
                    )
                )

                ready.remove(i)
                started_any = True

        if len(done) < total_ops:
            if running:
                next_time = min(end_t for (end_t, _) in running.values())
                if next_time == time:
                    time += 1
                else:
                    time = next_time
            else:
                time += 1

    tp = max(s.end for s in scheduled) if scheduled else 0
    p = cfg.addsub_units + cfg.muldiv_units
    speedup = (t1 / tp) if tp > 0 else 0.0
    efficiency = (speedup / p) if p > 0 else 0.0

    scheduled_sorted = sorted(scheduled, key=lambda x: (x.start, x.end, x.op_id))
    return SimulationResult(
        t1=t1,
        tp=tp,
        speedup=speedup,
        efficiency=efficiency,
        scheduled=scheduled_sorted,
    )


def format_schedule_table(scheduled: Iterable[ScheduledOp]) -> str:
    rows: List[str] = []
    rows.append("t_start | t_end | unit | out | op(args)")
    rows.append("------:|-----:|:-----|:----|:--------")
    for s in scheduled:
        args_str = ", ".join(s.args)
        rows.append(f"{s.start:>6} | {s.end:>5} | {s.unit_label} | {s.out} | {s.op}({args_str})")
    return "\n".join(rows)
