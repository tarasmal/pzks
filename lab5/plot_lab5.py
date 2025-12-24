from lab2 import build_parallel_form
from lab5.vector_sim import VectorMachineConfig, simulate_vector_machine
from lab5.plot_lab5_schedule import plot_vector_schedule_to_file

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

print("T1 =", sim.t1)
print("Tp =", sim.tp)
print("S  =", sim.speedup)
print("E  =", sim.efficiency)

plot_vector_schedule_to_file(
    sim,
    out_path="out/lab5_vector_schedule.png",
    title="Lab 5 — Vector system"
)
