# GBC Simulator

LEGO GBC（Great Ball Contraption）モジュールの3Dシミュレータ置き場です。
各リンクをブラウザで開くと動きます。
全シミュレータがリアルモード対応（表示セレクトで「リアル」を選択。柔らかい主光・質感・面取り風ハイライトの見た目v2で本物のレゴらしく表示します。通常表示リアルのSSAAは画質設定・適応品質に従い、重いときは自動で切れます。背景で「ダーク」を選ぶと黒〜濃紺のスタジオ背景、既定の水色（説明書風）は従来どおり）。ARモードでもリアル表示が使えます（表示セレクトで「リアル」を選んでいればAR開始時に引き継がれ、AR設定の表示でも「✨リアル」を選べます。ライティング設定もARに反映されます）。リアルモードでは表示セレクト横の💡ボタンからライティング（光の向き・高さ・明るさ・環境光・色温度・影の濃さ、朝日／昼／夕方／夜・室内灯／スタジオのプリセット）を調整できます。全シミュレータがVR対応しています（上部のVRボタンから、ボール視点ライド／機構入り込み／通常（部屋サイズ）の3モード。Meta Quest等のヘッドセットのブラウザで開いてください）。全シミュレータは軽量化済みです（インスタンシング・適応品質・FPS表示付き。重い端末では自動で解像度を下げて滑らかさを保ちます）。
ARのリアル表示は軽量シェーディングで描画します（スマホ負荷対策。URLに `?arl=0` を付けると従来のフルリアル）。

https://katsumatoon.github.io/gbc/

iPhone / Android で WebXR AR が使えないブラウザ（Safari、LINE等のアプリ内ブラウザ）から開いた場合、ARボタンを押すと EyeJack 経由で開き直します。

## ファイル一覧

- [GBC_4module_ball_loop.html](https://katsumatoon.github.io/gbc/GBC_4module_ball_loop.html) — 4モジュール連結ループ v20（同乗モード作り直し）。AR中に縮尺・回転・見え方・つつく・一時停止などボタン多数。軽量化済み（インスタンシング、FPS表示付き）
- [GBC_4module_ball_loop_v22.html](https://katsumatoon.github.io/gbc/GBC_4module_ball_loop_v22.html) — 4モジュール連結ループ v22（タイトル表記はv20のまま）。ARまわりの作り直し版。AR中は明るさと終了だけ、設置前は青い枠表示、縦ドラッグで固定部が透明化して駆動部が浮き上がる、目印リングは初期オフ。軽量化済み（インスタンシング、FPS表示付き）
- [GBC_Akiyuky_Belt-Module.html](https://katsumatoon.github.io/gbc/GBC_Akiyuky_Belt-Module.html) — Akiyukiのベルトモジュール
- [GBC_Akiyuky_Cup-to-Cup.html](https://katsumatoon.github.io/gbc/GBC_Akiyuky_Cup-to-Cup.html) — Akiyukiのカップリレー
- [GBC_Akiyuky_Cup-to-Cup_cupAngle.html](https://katsumatoon.github.io/gbc/GBC_Akiyuky_Cup-to-Cup_cupAngle.html) — カップリレー（カップ角度版）
- [GBC_Hiro_AlongTheRing.html](https://katsumatoon.github.io/gbc/GBC_Hiro_AlongTheRing.html) — HiroのAlong the Ring
- [GBC_Katsumata_Oldham.html](https://katsumatoon.github.io/gbc/GBC_Katsumata_Oldham.html) — KatsumataのOldham Coupling
- [GBC_Katsumata_Oldham_VR.html](https://katsumatoon.github.io/gbc/GBC_Katsumata_Oldham_VR.html) — OldhamのVR版（Meta Quest等のヘッドセット用）。ボール視点ライド／機構入り込み／通常（部屋サイズ）の3モード。VR中はトリガーでモード切替、グリップでライド中ボールの表示切替（非表示／半透明／そのまま）。終了はMetaボタン短押しのメニューからVR開始時の向きに合わせてモデルを正面に配置します。リアルモード対応（通常表示・VRパネル・左スティック押し込みで切替）。
- [GBC_Katsumata_Oldham_VR_poke.html](https://katsumatoon.github.io/gbc/GBC_Katsumata_Oldham_VR_poke.html) - Oldham VR版のつつく機能の試作（コントローラー先端でボールを押せる）
- [GBC_Katsumata_Oldham_VRlight.html](https://katsumatoon.github.io/gbc/GBC_Katsumata_Oldham_VRlight.html) - OldhamのVR軽量リアル試作（Quest 2実機テスト用。VRでリアル表示ONのときだけ軽いシェーディング経路を自動で使う。本番のOldhamは不変。?vrl=0で従来フルリアルと比較可）
- [oldham-sim-palette-v2-small.html](https://katsumatoon.github.io/gbc/oldham-sim-palette-v2-small.html) — Oldhamの21色パレット切り替え版
- [GBC_Katsumata_Pick-and-Release.html](https://katsumatoon.github.io/gbc/GBC_Katsumata_Pick-and-Release.html) — KatsumataのPick-and-Release
- [GBC_Katsumata_Shooter.html](https://katsumatoon.github.io/gbc/GBC_Katsumata_Shooter.html) — Katsumataのシューター
- [GBC_Rin_Ellipse.html](https://katsumatoon.github.io/gbc/GBC_Rin_Ellipse.html) — Rinの楕円モジュール
- [Rin_Ellipse_GBC_v11_AR.html](https://katsumatoon.github.io/gbc/Rin_Ellipse_GBC_v11_AR.html) — Rinの楕円モジュール AR版
- [GBC_Rin_Ellipse_VR.html](https://katsumatoon.github.io/gbc/GBC_Rin_Ellipse_VR.html) — Rin Ellipse のVR版（ボール視点ライド／機構入り込み／通常。トリガーでモード切替、右スティックで速度、A一時停止、Bコマ送り、X軌跡、Y追従ボール切替、グリップでボール表示切替）。リアルモード（左スティック押し込みで切替）対応
- [GBC_Rin_GenevaStop.html](https://katsumatoon.github.io/gbc/GBC_Rin_GenevaStop.html) — Rinのジュネーブストップ
- [GBC_Rin_GenevaStop_v15.html](https://katsumatoon.github.io/gbc/GBC_Rin_GenevaStop_v15.html) — ジュネーブストップ v15
- [GBC_Rin_GenevaStop_v17.html](https://katsumatoon.github.io/gbc/GBC_Rin_GenevaStop_v17.html) — ジュネーブストップ v17
- [WorkshopGBC_Shooter_3D-inst.html](https://katsumatoon.github.io/gbc/WorkshopGBC_Shooter_3D-inst.html) — ワークショップ用シューター3Dインスト
- [A26010_3Dinst_v5.html](https://katsumatoon.github.io/gbc/A26010_3Dinst_v5.html) — 3D組み立て説明

## メモ

- index.htmlはポータルページ（YouTube・X・イベント一覧へのリンクとシミュレータ一覧）。旧v18は2026-12-22に削除済み。
- 2026-12-24: AR縦ドラッグの固定部透明度を完全な透明（不透明度0%）まで下げられるようにした（該当12ファイル）。旧AR版3ファイル（4モジュールv20、GenevaStop v15、Ellipse v11 AR）は縦ドラッグ自体がないため対象外。
- 2026-12-27: OldhamのVR版（GBC_Katsumata_Oldham_VR.html）を追加。

