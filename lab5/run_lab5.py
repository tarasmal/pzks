from __future__ import annotations

from lab2 import build_parallel_form
from lab5.vector_sim import VectorMachineConfig, format_schedule_table, simulate_vector_machine

expr = "a*(b+(c+d)/e)+b*0+5+4-1*n"

res = build_parallel_form(expr)

cfg = VectorMachineConfig(
    addsub_units=1,
    muldiv_units=2,
    op_latency={
        "+": 1,
        "-": 1,
        "*": 2,
        "/": 2,
    },
)

sim = simulate_vector_machine(res.layers, cfg)

print("Expression:", expr)
print("T1 (послідовно) =", sim.t1)
print("Tp (на ПКС)     =", sim.tp)
print("S = T1/Tp       =", round(sim.speedup, 4))
print("E = S/P         =", round(sim.efficiency, 4))
print()
print(format_schedule_table(sim.scheduled))
