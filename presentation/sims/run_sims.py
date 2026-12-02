"""ngspice simulations of the ESWCap Rev C.1 front end.

Every netlist uses the part values on the Rev C.1 schematic
(Code/STM32G474/docs/circuit). Results are written to ../data/sim_*.csv and
plotted by ../plots/make_plots.py.

    python3 sims/run_sims.py
"""
import pathlib
import subprocess
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "data"
DATA.mkdir(exist_ok=True)


def run(netlist: str, vectors: list[str]) -> np.ndarray:
    """Run ngspice in batch mode and return the requested vectors as columns."""
    with tempfile.TemporaryDirectory() as td:
        out = pathlib.Path(td) / "out.txt"
        ctl = f"""
.control
set wr_singlescale
set wr_vecnames
option numdgt=9
run
wrdata {out} {' '.join(vectors)}
quit
.endc
"""
        cir = pathlib.Path(td) / "x.cir"
        cir.write_text(netlist.strip() + "\n" + ctl + "\n.end\n")
        r = subprocess.run(["ngspice", "-b", str(cir)], capture_output=True, text=True)
        if not out.exists():
            raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
        return np.loadtxt(out, skiprows=1)


def save(name, header, arr):
    np.savetxt(DATA / f"sim_{name}.csv", arr, delimiter=",", header=header, comments="")
    print(f"  wrote data/sim_{name}.csv  ({arr.shape[0]} rows)")


# Common C-mode front end: C1 1000u || C2 68n || R33 10M (blocking), DUT to FL=GND.
C_BLOCK = """
C1 vcap fh 1000u
C2 vcap fh 68n
R33 vcap fh 10Meg
"""


def rc_step():
    """RC step on the 98.6 kOhm range (U3 X0, R3) for three DUTs."""
    cols = []
    for c in ["1n", "4.7n", "10n"]:
        net = f"""* RC step
Vdrv drive 0 PWL(0 0 10u 0 10.01u 3.3)
R3 drive vcap 98.6k
R32 vcap adc 1k
Cadc adc 0 5p
{C_BLOCK}
Cdut fh 0 {c}
Cstray vcap 0 12p
.tran 50n 5m 0 50n uic
"""
        d = run(net, ["v(vcap)"])
        cols.append(d)
    t = cols[0][:, 0]
    arr = np.column_stack([t] + [np.interp(t, c[:, 0], c[:, 1]) for c in cols])
    save("rc_step", "t,v_1n,v_4n7,v_10n", arr[::10])


OSC_CORE = """
* COMP1 (inverting, DAC3 = 1.65 V, 70 mV hysteresis) -> PA0 -> U2 buffer
Vref ref 0 1.65
.model swh sw(vt=0 vh=0.035 ron=20 roff=1e9)
Vdd vdd 0 3.3
Sup vdd cmp ref vcap swh
Sdn cmp 0 vcap ref swh
Rpd cmp 0 1Meg
* ~20 ns comparator + SN74LVC1G34 propagation, rail-to-rail 3.3 V output
Rd cmp di 1k
Cd di 0 14p
Bbuf drive 0 V=3.3/(1+exp(-200*(v(di)-1.65)))
"""


def oscillator():
    """Free-running relaxation oscillator: period vs C on the 98.6 kOhm range."""
    rows = []
    wave = None
    for c in [10e-12, 22e-12, 47e-12, 100e-12, 220e-12, 470e-12, 1e-9, 2.2e-9, 4.7e-9, 10e-9]:
        T_est = 0.085 * 98.6e3 * (c + 12e-12)
        tstop = 60 * T_est + 50e-6
        net = f"""* oscillator
{OSC_CORE}
R3 drive vcap 98.6k
{C_BLOCK}
Cdut fh 0 {c}
Cstray vcap 0 12p
.ic v(vcap)=1.6
.tran {T_est/400} {tstop} 0 {T_est/400} uic
"""
        d = run(net, ["v(vcap)", "v(drive)"])
        t, v, drv = d[:, 0], d[:, 1], d[:, 2]
        up = np.where((drv[:-1] < 1.65) & (drv[1:] >= 1.65))[0]
        tr = t[up] + (1.65 - drv[up]) / (drv[up + 1] - drv[up]) * (t[up + 1] - t[up])
        per = np.diff(tr[5:])
        rows.append([c, per.mean(), per.std()])
        if abs(c - 1e-9) < 1e-15:
            sel = t < t[0] + 6 * per.mean()
            wave = np.column_stack([t[sel], v[sel], drv[sel]])
    save("osc_period", "c_dut,period,period_std", np.array(rows))
    save("osc_wave_1n", "t,v_vcap,v_drive", wave)


def bias_sequence():
    """Pre-charge -> isolate -> oscillate -> discharge, with V_BIAS = 20 V and 0 V."""
    out = {}
    for vb in [20, 0]:
        net = f"""* bias sequence, V_BIAS={vb}
Vbias vb 0 {vb}
R12 vb fh 4.8Meg
* SSR1 pre-charge (V_BIAS -> R9 47 -> FH) and SSR3 clamp (VCAP -> R11 1 -> GND), shared pin PB11
Vssr13 c13 0 PWL(0 0 1m 0 1.01m 1 300m 1 300.01m 0)
.model ssr sw(vt=0.5 vh=0.05 ron=0.5 roff=1e10)
S1 vb n9 c13 0 ssr
R9 n9 fh 47
S3 vcap n11 c13 0 ssr
R11 n11 0 1
* SSR2 discharge (FH -> R10 100 -> GND), PB13
Vssr2 c2 0 PWL(0 0 340m 0 340.01m 1)
S2 fh n10 c2 0 ssr
R10 n10 0 100
* oscillator enable window 302-330 ms (range 98.6 kOhm)
Ven en 0 PWL(0 0 302m 0 302.01m 1 330m 1 330.01m 0)
{OSC_CORE.replace('Sup vdd cmp ref vcap swh', 'Sup vdd cmpi ref vcap swh').replace('Sdn cmp 0 vcap ref swh', 'Sdn cmpi 0 vcap ref swh').replace('Rpd cmp 0 1Meg', 'Rpd cmpi 0 1Meg')}
Bgate cmp 0 V=v(cmpi)*(v(en)>0.5 ? 1 : 0)
R3 drive vcap 98.6k
{C_BLOCK}
Cdut fh 0 100n
Cstray vcap 0 12p
* D1 BAV199 clamp pair on VCAP (to 3V3 and GND)
.model bav199 d(is=5n n=1.9 rs=1.5 bv=85)
Vd3 v3 0 3.3
Dc1 vcap v3 bav199
Dc2 0 vcap bav199
.tran 2u 600m 0 20u uic
"""
        d = run(net, ["v(fh)", "v(vcap)", "v(drive)"])
        out[vb] = d
    t = out[20][:, 0]
    cols = [t]
    for vb in [20, 0]:
        d = out[vb]
        for k in (1, 2, 3):
            cols.append(np.interp(t, d[:, 0], d[:, k]))
    save("bias_seq", "t,fh_20,vcap_20,drive_20,fh_0,vcap_0,drive_0", np.column_stack(cols))


def kelvin():
    """4-wire Kelvin loop. Sweeps R_DUT on each sense range; 0.2 Ohm per lead."""
    rows = []
    ranges = [("R5", 98.9), ("R6", 993.6), ("R7", 98.6e3), ("R8", 4.7e6)]
    for rdut in np.logspace(-1, 7.5, 52):
        for name, rs in ranges:
            net = f"""* Kelvin
Vdd vdd 0 3.3
Vref vref 0 0.405
* OPAMP1: VINP = MUXR_COM, VINM = VREF; output 0..3.3 V to Q1 gate via R14
Gint 0 opo VALUE={{2e-4*(v(mux)-v(vref))}}
Copo opo 0 1n
Ropo opo 0 1e9
.model dcl d(is=1e-14 n=0.05)
Dhi opo vdd dcl
Dlo 0 opo dcl
R14 opo g 1k
R13 vdd g 100k
.model pq pmos(level=1 vto=-0.9 kp=0.5 lambda=0.01)
M1 dq g vdd vdd pq
.model d1n4148 d(is=2.5n n=1.75 rs=0.6)
D6 dq fhi d1n4148
* force leads (carry current) and sense leads (high-Z)
Rlf1 fhi fh 0.2
Rdut fh fl {rdut}
Rlf2 fl fli 0.2
Rls1 fh shi 0.2
Rls2 fl sli 0.2
Rinh shi 0 1e12
Rinl sli 0 1e12
* K2A -> MUXR_COM -> U4 -> sense resistor
Rsw fli mux 1.0
R{name} mux 0 {rs}
.op
"""
            d = run(net.replace(".op", ".tran 0.2u 1m 0 0.5u uic"), ["v(fhi)", "v(fli)", "v(shi)", "v(sli)", "v(mux)", "v(g)"])
            last = d[-1]
            v_fhi, v_fli, v_sh, v_sl, v_mux, v_g = last[1:7]
            i = v_mux / rs
            rows.append([rdut, rs, i, (v_sh - v_sl) / i, (v_fhi - v_fli) / i, v_fhi, v_mux, v_g])
    save("kelvin", "r_dut,r_sense,i,r_4w,r_2w,v_fh,v_mux,v_gate", np.array(rows))


def tia():
    """TIA: U1A LMC6482, R16 10M || C4 10p, VBIAS 1.65 V. Leakage FH->FL with/without guard."""
    rows = []
    for rdut in np.logspace(np.log10(15e6), np.log10(1e10), 30):
        res = [rdut]
        for leak in ["1e15", "5e10"]:   # guarded (leak lands on guard) vs unguarded 50 G FR4 surface path
            net = f"""* TIA
Vfh fh 0 2.70
Vb vb 0 1.65
Rdut fh fl {rdut}
Rleak fh fl {leak}
Ib fl 0 20f
R16 fl out 10Meg
C4 fl out 10p
Eop out 0 VALUE={{max(0.005, min(3.29, 1e6*(v(vb)-v(fl))))}}
.tran 10u 5m 0 10u
"""
            d = run(net, ["v(out)"])
            vout = d[-1, 1]
            r_est = 10e6 * (2.70 - 1.65) / (1.65 - vout) if vout < 1.6499 else np.inf
            res += [vout, r_est]
        rows.append(res)
    save("tia", "r_dut,vout_guard,r_guard,vout_noguard,r_noguard", np.array(rows))

    # step response for 100 MOhm DUT with 2 pF across it
    net = """* TIA step
Vfh fh 0 PWL(0 1.65 100u 1.65 101u 2.70)
Vb vb 0 1.65
Rdut fh fl 100Meg
Cp fh fl 2p
R16 fl out 10Meg
C4 fl out 10p
Eop out 0 VALUE={max(0.005, min(3.29, 1e6*(v(vb)-v(fl))))}
.tran 1u 1.5m 0 1u
"""
    d = run(net, ["v(out)"])
    save("tia_step", "t,vout", d[:, [0, 1]])


if __name__ == "__main__":
    for f in (rc_step, oscillator, bias_sequence, kelvin, tia):
        print(f.__name__)
        f()
