---
slug: ecs-vs-eks
title: ECS と EKS（Kubernetes）の違い
domain: コンピューティング
---

# ECS と EKS（Kubernetes）の違い

## 仕組みの要点

- ECS と EKS は、どちらもコンテナ（アプリとその実行に必要なものを1つにまとめたもの）を動かし、台数の維持や入れ替えを管理するサービス（コンテナオーケストレーター）です。違いは、ECS（Amazon Elastic Container Service）が AWS 独自の仕組みであるのに対し、EKS（Amazon Elastic Kubernetes Service）はオープンソースの Kubernetes（k8s）を AWS が管理して提供するサービスである点です。

### ECS（AWS::ECS::Cluster / aws_ecs_cluster）

- AWS が作った独自の仕組みなので、AWS の外（オンプレミスやほかのクラウド）では使えません。
- 基本になるものは次の3つです。
  - **タスク定義**（AWS::ECS::TaskDefinition / aws_ecs_task_definition）：どのコンテナイメージを、CPU・メモリをいくつ使って動かすかを書く設定です。
  - **サービス**（AWS::ECS::Service / aws_ecs_service）：タスクを何個動かし続けるかを決め、止まったタスクがあれば起動し直します。
  - **タスク**：タスク定義に従って実際に動いているコンテナ（1つまたは複数）です。
- 管理部分（コントロールプレーン）の料金は無料です。料金は、コンテナを動かす EC2 や Fargate などの分だけかかります。
- コンテナに AWS の権限を渡す IAM のタスクロールや、ALB（aws_lb）との連携が、最初から簡単に設定できます。

### EKS（AWS::EKS::Cluster / aws_eks_cluster）

- 中身はオープンソースの Kubernetes なので、Pod、Deployment、Service などの YAML を `kubectl` や Helm で扱います。同じやり方がオンプレミスや Google Cloud・Azure でも使えます。
- 管理部分（コントロールプレーン）の料金は、標準サポートの Kubernetes バージョンではクラスター1つにつき 1 時間あたり $0.10 です（1か月を約 730 時間とすると月 $70 ほど）。標準サポートが終わったバージョンを使い続ける拡張サポートでは、1 時間あたり $0.60 になります（2026-12-23 に AWS の料金ページで確認）。
- Kubernetes のバージョンアップを定期的に自分で行う必要があります。ALB 用の AWS Load Balancer Controller などの追加部品も自分で入れます。そのぶん自由度が高く、周辺のツール（エコシステム）もたくさんあります。

### 共通点：コンテナを動かす場所

- どちらも、コンテナを動かす場所（コンピューティング）は、EC2（自分でサーバーを管理する）と AWS Fargate（サーバーの管理がいらない）から選べます。ECS のサービスでは launch_type（起動タイプ）やキャパシティープロバイダーで指定し、EKS ではマネージドノードグループ（aws_eks_node_group）や Fargate プロファイル（aws_eks_fargate_profile）を使います。

### 比較表

| 項目 | ECS | EKS |
|---|---|---|
| 仕組み | AWS 独自 | オープンソースの Kubernetes |
| AWS 以外での利用 | できない | オンプレミス・GCP・Azure でも同じやり方 |
| 扱う単位 | タスク定義・サービス・タスク | Pod・Deployment・Service（YAML、kubectl、Helm） |
| 管理部分の料金 | 無料 | 標準サポートで $0.10/クラスター/時間 |
| バージョンアップ | Kubernetes のバージョンアップはない | 定期的に自分で行う |
| 追加部品 | IAM タスクロール・ALB 連携が組み込み | AWS Load Balancer Controller などを自分で入れる |
| 動かす場所 | EC2 / Fargate | EC2 / Fargate |

### SAA での見分け方

- 「既存の Kubernetes を移行」「オープンソース」「オンプレやほかのクラウドと同じ運用」と書いてあれば EKS を選びます。
- 「運用負荷を最小に」「AWS ネイティブ」と書いてあれば、ECS（＋Fargate）を選びます。

## よく混同する点・勘太さんの誤答傾向

- 2026-12-23：「k8sとecs何が違う？」という質問がありました。k8s は Kubernetes の略で、AWS で Kubernetes を使うサービスが EKS です。ECS は Kubernetes ではなく、AWS 独自のコンテナ管理サービスです。

## 勘太さんの質問と回答

### k8s と ECS は何が違う？（2026-12-23）

- どちらもコンテナを動かして管理する仕組みですが、ECS は AWS 独自の仕組みで、EKS は世界標準の Kubernetes（k8s）を AWS が管理してくれるサービスです。
- **ECS**（aws_ecs_cluster）：AWS が作った独自の仕組みなので、AWS の外では使えません。登場するものが少なく、タスク定義（aws_ecs_task_definition、どのイメージを CPU・メモリいくつで動かすか）、サービス（aws_ecs_service、何個動かし続けるか）、タスク（動いているコンテナ）の3つが基本です。管理部分（コントロールプレーン）は無料です。IAM のタスクロールや ALB との連携も最初から簡単にできます。
- **EKS**（aws_eks_cluster）：中身はオープンソースの Kubernetes なので、Pod、Deployment、Service などの YAML を `kubectl` や Helm で扱います。同じやり方がオンプレや GCP・Azure でも使えます。管理部分はクラスター1つにつき月 $70 ほど（$0.10/時間）かかります。Kubernetes のバージョンアップを定期的に自分でやる必要があり、ALB 用のコントローラーなどの追加部品も自分で入れます。そのぶん自由度が高く、周辺ツールもたくさんあります。
- どちらも、コンテナを動かすサーバーは EC2 と Fargate（サーバー管理なし）から選べます。
- **SAA での見分け方**：「既存の Kubernetes を移行」「オープンソース」「オンプレやほかのクラウドと同じ運用」と書いてあれば EKS を選びます。「運用負荷を最小に」「AWS ネイティブ」と書いてあれば、ECS（＋Fargate）を選びます。
- **実際の会社だと**：AWS だけで使うなら ECS＋Fargate で Terraform を書くのがいちばん楽です。もともと Kubernetes に慣れたチームがいる場合や、マルチクラウドの方針がある場合に EKS を選ぶことが多いです。
- 根拠：https://aws.amazon.com/eks/pricing/ 、https://aws.amazon.com/ecs/pricing/

## 実際の会社だと

社員は Okta で認証し、入口の aws_iam_role（入口ロール）からスイッチロールして dev / 本番アカウントに入ります。AWS だけで使うサービスなら、ECS＋Fargate で Terraform（aws_ecs_cluster、aws_ecs_task_definition、aws_ecs_service）を書くのがいちばん楽です。もともと Kubernetes に慣れたチームがいる場合や、マルチクラウドの方針がある場合に EKS（aws_eks_cluster）を選ぶことが多いです。

## 出題履歴
<!-- AUTO:history:start -->
（まだ出題されていません）
<!-- AUTO:history:end -->

## 図

- まだありません。作るなら：ECS（クラスターの中のサービス・タスク）と EKS（クラスターの中の Pod と、自分で入れる AWS Load Balancer Controller）を並べ、どちらも動かす場所が EC2 / Fargate であることを示す比較図。

## 関連トピック

- [iam:PassRole（サービスにロールを渡す権限）](iam-passrole.md)：ECS のタスクロール・タスク実行ロールを ECS に渡すときにも iam:PassRole が必要
