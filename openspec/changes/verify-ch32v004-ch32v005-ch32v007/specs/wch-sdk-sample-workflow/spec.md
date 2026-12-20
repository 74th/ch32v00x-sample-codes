# Spec Delta

## ADDED Requirements

### Requirement: CH32V004のWCH SDK段階的検証

CH32V004F6U1 のWCH SDKサンプルは CH32V002 の対応する検証項目を基準に、デバイス別のマトリクスと証跡で追跡しなければならない（SHALL）。

#### Scenario: ビルドと実機観測
- **WHEN** CH32V004F6U1 のWCH SDKサンプルを検証する
- **THEN** 対象のメモリ配置と固定ツールで build し、固定 minichlink の事前検出・識別・全量 readback を経て Pico で機能を観測する
- **AND** フレームワーク・対象型番・配線・ツール・成果物・段階別結果を記録する

#### Scenario: 実行できない項目
- **WHEN** 実装、配線、治具または期待条件の制約で対象試験を実行できない
- **THEN** 理由と確認済み範囲を記録し、build と flash のみの成功を実機観測済みとしない
