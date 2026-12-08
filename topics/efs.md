---
slug: efs
title: Amazon EFS
domain: ストレージ
---

# Amazon EFS

## 仕組みの要点

- AWS::EFS::FileSystem / aws_efs_file_system（EFS）は、複数 AZ の多数の Linux インスタンスから同時にマウントできる、POSIX 互換の共有ファイルシステムです。
- AZ ごとに aws_efs_mount_target（マウントターゲット）を作って接続します。

## よく混同する点・勘太さんの誤答傾向

- 2026-11-21 に「io2 の EBS Multi-Attach」を選びました。EBS は1つの AZ の中でしか接続できず、Multi-Attach も同じ AZ のインスタンス限定です。

## 実際の会社だと

複数 AZ の Web サーバーでアップロードファイルを共有するときや、コンテナの永続領域として EFS を使います。

## 出題履歴

<!-- AUTO:history:start -->
| 日付 | 問題 | 論点 | 結果 |
|---|---|---|---|
| 2026-11-21 | [Set 17 Q2](../sets/2026-11-21-set17.md) | 複数 AZ で共有する POSIX ファイルシステム（EFS） | ❌（A→B） |
| 2026-12-08 | [Set 30 Q6](../sets/2026-12-08-set30.md) | 複数 AZ で共有する POSIX ファイルシステム（EFS） | 未回答 |
<!-- AUTO:history:end -->

## 図

- まだありません。

## 関連トピック

- [マルチ AZ 構成（ALB ＋ Auto Scaling グループ）](multi-az-alb-asg.md)：複数 AZ の Web サーバーでファイルを共有
