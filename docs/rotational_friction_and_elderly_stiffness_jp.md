# 高齢者の関節の理論上の可動域・抵抗範囲はどのように出すのか？
*（Joint Module v2 における高齢者関節の硬さ再現と評価ガイド）*

## 1. 課題（なぜこの整理が必要か）
従来の介護実習で使われるマネキンや健常者同士のロールプレイでは、高齢者特有の**可動域の狭さ**、**限界付近の突っ張り感**、**急に動かされたときの防御的なこわばり**を再現できません（[Sugiyama_B4_Progress_Summary.md](../Sugiyama_B4_Progress_Summary.md)）。

**Joint Module v2**（[3dprint/v2/README.md](../3dprint/v2/README.md)）では、小型サーボ（`SG90`）で摩擦板の締め付け力を変える**摩擦クラッチ**と、角度・速度を測る磁気エンコーダ（`AS5600`）を組み合わせてこれを解決します。

ただし、v2 が本当に高齢者の関節らしく動くかを検証するには、次の2点を整理する必要があります。
1. **単純な摩擦でどうやって人の関節を真似るのか？** 一定の摩擦はどの角度でも同じ重さになりますが、人の関節は限界付近で急に硬くなったり、速く動かされるとこわばったりします。
2. **目標となる数値はどこから出すのか？** 単一の医学論文だけで「健常高齢者の肩・肘の完全な抵抗カーブ」が揃っている例は少ないため、複数の臨床・ロボティクス研究（[related_work/README.md](../related_work/README.md)）を組み合わせて理論値を導きます。

---

## 2. 基本用語のやさしい整理

![概要：加齢による肩可動域の縮小と3種類の抵抗タイプ](images/fig0_elder_rom_and_friction_types.png)

* **可動域（ROM：Range of Motion）：** 関節が無理なく曲げ伸ばしできる角度の範囲。
* **トルク（$\tau$、単位 $\text{Nm}$）：** 関節を回すときのねじり抵抗。押す力（$\text{N}$）× 関節中心から押す位置までの距離（$\text{m}$）で決まります。
* **摩擦（ドラッグ）：** 動かす向きに逆らう抵抗。バネとは違い、**手を離しても元に戻らずその位置で止まる**のが特徴です。
* **ヒステリシス：** 曲げるときと伸ばすときの抵抗の差。往復運動で組織の抵抗によって失われるエネルギーを表し、加齢とともに大きくなります。
* **回転剛性（$K$、単位 $\text{Nm/}^\circ$ または $\text{Nm/rad}$）：** 関節を曲げるにつれて抵抗がどれくらい急に強くなるかを表す数値。トルク–角度グラフ上の**傾き**そのものです。（$1\text{ rad} \approx 57.3^\circ$ なので、$\text{Nm/rad} = \text{Nm/}^\circ \times 57.3$ で変換できます）
* **拘縮（こうしゅく）：** 介護現場でよく見られる、関節まわりの組織が硬く縮んで通常の可動域まで動かなくなった状態。
* **防御性緊張（ガーディング）：** 介護者が腕を速く・乱暴に動かしたとき、高齢者が無意識に力を入れて腕を硬くしてしまう反応。

---

## 3. v2 で高齢者の関節の「感触」を再現する方法
角度センサ（$\theta_1$）と動かす速さ（$\omega$）に合わせてサーボの締め付け力（$N$）をリアルタイムに調整することで、3つの挙動を作り分けます。

![図1：回転摩擦の制御モードとトルク–角度の計測原理](images/fig1_friction_modes_and_measurement.png)

1. **一定の抵抗（固定締め付け・図1A）：** サーボ角度を固定すると、曲げ（$+\tau_f$）と伸ばし（$-\tau_f$）で平らな長方形のループを描きます。これにより、加齢で増える往復エネルギー損失（**ヒステリシス**）を再現できます（[Such et al., 1975](../related_work/such_1975_knee_stiffness_hysteresis.md)）。
2. **限界付近の突っ張り（角度に応じた締め付け・図1B）：** 中間域は軽く保ち、可動域の終盤で締め付けを強めると、平らな摩擦が右肩上がりの傾き（$K_{\text{eff}} = \Delta\tau / \Delta\theta$）に変わります。これにより「途中までは柔らかいが、限界の手前から急に硬くなる」高齢者特有の感触を再現できます（[Gajdosik et al., 1999](../related_work/gajdosik_1999_elderly_passive_torque.md)、[Lee et al., 2025](../related_work/lee_2025_frozen_shoulder_stiffness.md)）。
3. **急な動きへのこわばり（速度に応じた締め付け・図1B）：** 速く動かされたときだけ締め付けを強めることで、ゆっくり丁寧に扱えば軽く、乱暴に動かすと硬くなる**防御性緊張・痙縮**を再現できます（[Ochala et al., 2004](../related_work/ochala_2004_aging_musculotendinous_stiffness.md)、[Alibiglou et al., 2008](../related_work/alibiglou_2008_intrinsic_reflex_stiffness.md)）。

---

## 4. ロードセルでの摩擦計測方法
評価治具（[animate_loadcell_ja.py](../3dprint/v2/animate_loadcell_ja.py)）では、関節中心から **$r = 90\text{ mm}$（$0.090\text{ m}$）** の位置にロードセルを取り付け、`AS5600` の角度 $\theta_1$ と同時に押す力 $F$ を記録します。

1. **力をトルクに変換する：** $\tau = F \times 0.090\text{ m}$（水平面内で動かすと腕の重さによる誤差をなくせます）。
2. **純粋な摩擦トルク（$\tau_f$）を取り出す：** 一定速度で往復させ、行きと帰りの差の半分をとります（図1A）。
   $$\tau_f = \frac{\tau_{\text{行き}} - \tau_{\text{帰り}}}{2}$$
   *（これによりセンサのゼロ点ズレが自動で打ち消されます。動き出す直前の小さなピークが静止摩擦＝ブレイクアウェイです）*
3. **剛性と速度反応を評価する：**
   - **角度依存モード：** 終盤の立ち上がり区間における傾き $\Delta\tau_f / \Delta\theta$ を算出します。
   - **速度依存モード：** ゆっくり動かしたとき（例：$5^\circ/\text{s}$）と速く動かしたとき（例：$60^\circ/\text{s}$）の抵抗差を比べます。

---

## 5. 理論上の可動域・抵抗範囲の出し方と先行研究との比較

単一の論文に全データが揃っていないため、目標値は次の **4ステップ** で算出します。

1. **理論上の可動域（$\theta_{\max}$）を決める：** 臨床の年齢別統計から設定します。健常高齢者（75–84歳）の肩屈曲は **約 $140^\circ\text{–}145^\circ$**（[Gill 2020](../related_work/gill_2020_shoulder_rom_normative.md)）、拘縮・五十肩では **$70^\circ\text{–}100^\circ$ 未満**（[Offenbächer 2014](../related_work/offenbacher_2014_elderly_contractures.md)、[Lee 2025](../related_work/lee_2025_frozen_shoulder_stiffness.md)）が目安です。
2. **トルク範囲（$\tau_{\text{base}} \to \tau_{\max}$）を決める：** 中間域は軽く（**約 $0.10\text{ Nm}$**、[Chesworth 1989](../related_work/chesworth_1989_passive_ankle_stiffness.md)）、介護時の抵抗基準は日本の介護訓練ロボット **CaTARo** の実測値（**$0.42\text{–}0.73\text{ Nm}$**、[Wu 2018](../related_work/lee_wu_2018_cataro_joint_torque.md)）から v2 上限（**$0.81\text{–}0.98\text{ Nm}$**）に合わせます。
3. **立ち上がり幅（$\Delta\theta$）を計算する：** 上肢の剛性データ（[Alibiglou 2008](../related_work/alibiglou_2008_intrinsic_reflex_stiffness.md)）から目標の傾き $K_{\text{target}}$ を選び、v2 のトルク変化幅（$\Delta\tau = 0.71\text{ Nm}$）を割って立ち上がり区間を求めます。
   $$\Delta\theta = \frac{\Delta\tau}{K_{\text{target}}}, \qquad \text{立ち上がり開始角 } \theta_0 = \theta_{\max} - \Delta\theta$$
4. **速度による増加幅を決める：** 速く動かされたときに抵抗を **約 +55%** 増やす（[Ochala 2004](../related_work/ochala_2004_aging_musculotendinous_stiffness.md)）、または高抵抗へ切り替えるルールを設定します。

#### v2 での設定例（$0.10 \to 0.81\text{ Nm}$、$\Delta\tau = 0.71\text{ Nm}$）

| 症状モード | 目標可動域（$\theta_{\max}$） | 目標剛性（$K$） | 立ち上がり区間（$\theta_0 \to \theta_{\max}$） | 速度ルール |
| :--- | :---: | :---: | :---: | :--- |
| **健常高齢者** | $145^\circ$ | $2.0\text{–}8.1\text{ Nm/rad}$ (`0.036–0.14 Nm/°`) | 終盤 $5^\circ\text{–}20^\circ$（$125^\circ\text{–}140^\circ \to 145^\circ$） | 速い動きで +55% |
| **拘縮・五十肩** | $80^\circ\text{–}90^\circ$ | $20\text{ Nm/rad}$ 以上（ハードストップ） | 限界直前 $\le 2^\circ$ | 強い動き出しロック |
| **弛緩性麻痺（片麻痺）** | フル（$180^\circ$） | $0\text{ Nm/rad}$ | なし（サーボ $0^\circ$） | なし |

![図2：定量ベンチマーク（v2 ロードセル計測範囲と先行研究の比較）](images/fig2_v2_vs_human_benchmarks.png)

### v2 は実測のヒト数値とどれくらい合うか？
* **トルクの大きさ（図2A・1対1で一致）：** v2 の **$0.10\text{–}0.81\text{ Nm}$**（ロードセル $1.1\text{–}9.0\text{ N}$、理論最大 **$0.98\text{ Nm}$**）は、CaTARo の高齢者介護ベンチマーク（**$0.42\text{–}0.73\text{ Nm}$**）をそのままカバーします。※足関節の受動トルク（[Gajdosik 1999](../related_work/gajdosik_1999_elderly_passive_torque.md)：約 $12.6\text{ Nm}$）は体重を支える部位のため約13倍大きく、ここでは「手前から急に立ち上がるカーブ形状」の参考のみに用います。
* **剛性の傾き（図2B・上肢レンジと重なる）：** 終盤 $2^\circ\text{–}20^\circ$ のランプで **$2.0\text{–}20.3\text{ Nm/rad}$**（`0.036–0.36 Nm/°`）を出せるため、**健常肘（$2\text{–}25\text{ Nm/rad}$）**や**健常肩（$10\text{–}35\text{ Nm/rad}$）**の傾きと重なります（[Alibiglou 2008](../related_work/alibiglou_2008_intrinsic_reflex_stiffness.md)）。重度拘縮の傾き（**$40\text{–}80+\text{ Nm/rad}$**）は v2 の最大トルク上限を超えるため、$\Delta\theta \le 1^\circ$ の急停止（**ハードストップ**）として表現します。
* **日本人高齢者の研究について：** 日本整形外科学会（JOA）・日本リハビリテーション医学会（JARM）の基準や国内研究（Hirata ら 2020、Kubo ら、Nakamura ら）でも、加齢により肩外旋や足関節背屈が低下しやすく、高齢者では筋以外の組織（神経など）の硬さが大きく影響することが報告されています。上肢のトルク値としては、日本の介護ロボ研究である **CaTARo**（[lee_wu_2018_cataro_joint_torque.md](../related_work/lee_wu_2018_cataro_joint_torque.md)）が最も直接的な基準になります。

---

## 6. リポジトリ内の関連資料
* **研究進捗・過去試作データ：** [Sugiyama_B4_Progress_Summary.md](../Sugiyama_B4_Progress_Summary.md)
* **Joint Module v2 設計・力計算：** [3dprint/v2/README.md](../3dprint/v2/README.md)
* **ロードセル評価治具アニメーション：** [3dprint/v2/animate_loadcell_ja.py](../3dprint/v2/animate_loadcell_ja.py)
* **先行研究サーベイ一覧（14論文）：** [related_work/README.md](../related_work/README.md)
