# jpn-grid-topology

Anonymized topology of the Japanese bulk power grid (154 kV and above, plus the 132 kV system of Okinawa).

The dataset contains **topology only**: which buses are connected by which kind of branch, the area each bus belongs to, and its voltage class. It is meant for research on network structure (connectivity, robustness, graph-based methods) and as a skeleton on which users can build their own models from public sources.

![abstract layout of the topology](figures/topology_abstract.png)

The figure uses an abstract, force-directed layout inside each area. It is **not geographic**.

## Contents

| File | Description |
|---|---|
| `data/buses.csv` | `bus_id`, `area`, `voltage_kv` |
| `data/branches.csv` | `branch_id`, `from_bus`, `to_bus`, `kind`, `from_kv`, `to_kv`, `normally_closed` |
| `data/summary.json` | counts by area, voltage and branch kind |
| `scripts/draw_topology.py` | draws the figure from the two tables |

### `buses.csv`

- `bus_id`: anonymous identifier. The same facility keeps the same ID across releases.
- `area`: one of the ten general transmission and distribution areas: `hokkaido`, `tohoku`, `tokyo`, `chubu`, `hokuriku`, `kansai`, `chugoku`, `shikoku`, `kyushu`, `okinawa`. A bus belongs to the area of the utility that operates it, which is not always the area it lies in.
- `voltage_kv`: nominal voltage class (500, 275, 220, 187, 154, 132 kV). Buses include substation buses (one per voltage, and one per bus section where sections are operated apart), power-station connection points, tap (T-branch) points on lines, and customer terminals.

### `branches.csv`

- `kind`:
  - `line`: AC transmission line or line section between two buses (including AC interconnections between areas). Parallel circuits between the same pair of buses are merged into one row.
  - `transformer`: transformation between two voltage classes at one site. Parallel banks are merged into one row.
  - `bus_coupler`: coupling between two sections of the same bus.
  - `dc_link`: HVDC link, back-to-back converter or frequency converter (50/60 Hz). Parallel units are merged.
- `from_kv`, `to_kv`: voltage class of `from_bus` and `to_bus`.
- `normally_closed`: `1` if the branch is closed in the normal operating configuration, `0` if it is normally open.

Buses outside Okinawa that do not reach the main system through normally closed branches are left out.

## What is not included

Names of facilities, coordinates, line lengths, impedances, ratings, transformer capacities, numbers of circuits or banks, generators (location, capacity, fuel) and demand are **not** included. Some of these are derived from sources whose terms do not allow redistribution; others are withheld so that the anonymous IDs cannot be traced back to real facilities.

Users who need electrical parameters or demand have to build them from public sources themselves, for example:

- OCCTO (Organization for Cross-regional Coordination of Transmission Operators): area supply and demand, interconnection capacities, flows on major lines.
- The system information published by each transmission and distribution company.

## Impedances

Impedances (line constants and transformer constants) are **not** included, because the sources they come from do not allow redistribution. Users who need them should either

- obtain the impedance tables (tables of line constants and system constants) published by each general transmission and distribution company themselves, under that company's terms of use, or
- estimate them from typical per-kilometre values for each voltage class (and conductor type) and from line lengths that they measure themselves, for example on the REI grid GIS, together with typical percent impedances for transformers.

Please do not add these tables, or values copied from them, to this repository or redistribute them.

## Sources and method

- The network skeleton (lines and substations) is based on the power-grid GIS of the **Renewable Energy Institute (REI, 自然エネルギー財団)**.
- The topology also refers to the **system diagrams (系統図) published by each of the ten general transmission and distribution companies** (Hokkaido, Tohoku, TEPCO, Chubu, Hokuriku, Kansai, Chugoku, Shikoku, Kyushu and Okinawa). Terminal identification, bus sections and normal switching states were checked against these diagrams, the capacity tables published by the same companies and OCCTO, and measured line flows for fiscal year 2025.
- Some terminal identifications (for example, confirming a substation near the end of a line, or customer sites) also referred to OpenStreetMap (© OpenStreetMap contributors, available under the Open Database License). No names, coordinates or geometries from OpenStreetMap are included in this dataset.
- The topology corresponds to fiscal year 2025 (April 2025 to March 2026).

## Disclaimer

This dataset was compiled from public sources and may contain errors, such as missing or incorrect connections, bus sections or switching states. It is provided "as is", without warranty of any kind. The authors accept no liability for any loss or damage arising from the use of this dataset, including damage caused by inconsistencies in the topology. If you find an error, please let us know through an issue in this repository; we will correct it in the next release.

## License

- Data (`data/`, `figures/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please cite this repository, REI as the source of the underlying grid GIS, the general transmission and distribution companies as the source of the system diagrams the topology refers to, and OpenStreetMap contributors as the sources.
- Code (`scripts/`): MIT License (see `LICENSE`).

---

## 日本語の概要

日本の基幹系統（154 kV以上と沖縄の132 kV）の、匿名化したトポロジーです。母線どうしが何の枝（線路・変圧器・母線連絡・直流）でつながっているか、母線のエリアと電圧階級、枝の常時の開閉だけを収めています。

設備名、座標、こう長、インピーダンス、容量、変圧器容量、回線数・バンク数、発電機（位置・容量・燃料）、需要は含みません。インピーダンスは元の資料の再配布ができないため含みません。必要な場合は、各一般送配電事業者が公表しているインピーダンス表を各自で取得するか、電圧階級ごとの代表値と各自で測ったこう長から推定してください（表やその転記値を本リポジトリに加えたり再配布したりしないでください）。系統の骨格は自然エネルギー財団（REI）の電力系統GISに基づいています。トポロジーは各一般送配電事業者（10社）が公表している系統図も参照しており、端点・母線区分・常時の開閉状態は、これらの系統図、各社とOCCTOの公表資料、2025年度の潮流実績で確かめています。線路の端点の同定の一部には OpenStreetMap（© OpenStreetMap contributors、ODbL）も参照しました。OpenStreetMap の名称・座標・形状は含みません。図はエリアごとの抽象配置で、地理上の位置ではありません。

**免責**：本データセットは公開資料をもとに作成したもので、接続・母線区分・開閉状態の欠落や誤りなど、誤りを含む可能性があります。現状のまま提供し、いかなる保証もしません。本データセットの利用によって生じた損害（トポロジーの不整合によって生じた損害を含む）について、著者は責任を負いません。誤りに気づいた場合は、リポジトリのIssueで知らせていただければ次の版で修正します。
