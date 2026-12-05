# 推しの愛用品ノート / OSHI PICKS

TWICE をはじめとする K-POP アイドル・俳優が、番組や SNS で紹介した愛用品を、ブランド名・品番・価格まで特定して記録するアフィリエイトメディアです。GitHub Pages（`main` ブランチのルート）で公開しています。

公開URL: https://xoxoju-ops.github.io/oshi_closet/

## ファイル構成

```
index.html                              トップ
articles/nayeon-gelatopique-pajama.html 第1回：TWICEナヨン×ジェラート ピケ
articles/nayeon-mina-ep03-favorites.html 第2回：TWICEナヨン・ミナ『AT NAYEON's』EP.03
articles/tao-tsuchiya-in-the-bag.html 第3回：土屋太鳳 VOGUE JAPAN「In The Bag」
about.html                              運営者情報・編集方針・広告について
privacy.html                            プライバシーポリシー
404.html                                404（noindex）
sitemap.xml / robots.txt                Search Console 用
assets/style.css                        全ページ共通CSS
assets/img/                             写真（Pexelsのイメージ写真）・favicon・OGP
_src/photos.py                          Pexels原本の取得とトリミング
_src/jpwrap.py                          カタカナ語を <span class="nw"> で囲む（行分割対策）
_tools/check.py                         WebKit/Chromium の横はみ出し・画像・JSON-LD検査
_tools/lines.py                         行頭の禁則・最終行の1〜2文字を検査
```

## 記事を追加するとき

1. `articles/` に HTML を追加（`nayeon-gelatopique-pajama.html` を雛形に）。
2. カタカナ語の途中改行を防ぐため、HTML に `_src/jpwrap.py` をかける。
   ```bash
   python3 _src/jpwrap.py articles/new-article.html
   ```
3. レイアウトを確認（要 WebKit の共有ライブラリ。環境変数は実行環境に合わせる）。
   ```bash
   WK_EXTRA_LIBS=/workspace/work/wk/libpath python3 _tools/check.py
   WK_EXTRA_LIBS=/workspace/work/wk/libpath python3 _tools/lines.py webkit
   ```
   390 / 360 / 320 / 1280px で `scrollWidth == clientWidth`、はみ出し要素0を確認。
4. `sitemap.xml` に URL を追加し、`index.html` の Archive と Latest を更新。

## アフィリエイトリンクの差し替え

記事内の購入ボタンには `data-aff-slot` を付けています。楽天アフィリエイトの URL が取れたら、同じスロットの `href` を差し替えるだけで反映されます。

| data-aff-slot | 現在のリンク先 | 用途 |
| --- | --- | --- |
| `usagi-gelatopique-ribbon` | USAGI ONLINE 商品ページ（PIQ0126F0147） | 公式商品ページ |
| `rakuten-gelatopique-ribbon` | 楽天アフィリエイト（楽天市場「ジェラートピケ リボン ロンT」検索へ） | 楽天の検索結果 |
| `rakuten-gelatopique-brand` | 楽天アフィリエイト（Rakuten Fashion ジェラート ピケ ブランドページへ） | ブランド一覧 |
| `rakuten-usagi-store` | 楽天アフィリエイト（楽天市場 USAGI ONLINE 公式ストアへ） | 公式ストア |
| `rakuten-tochigi-three` | 楽天アフィリエイト（THREE アドバンスド コンシーラーワンド） | 土屋太鳳 コンシーラー |
| `rakuten-tochigi-masonpearson` | 楽天アフィリエイト（メイソン ピアソン ポケットブリッスル） | 土屋太鳳 ブラシ |
| `rakuten-tochigi-tomford` | 楽天アフィリエイト（トム フォード ジャスミン ルージュ 50mL） | 土屋太鳳 香水 |
| `rakuten-tochigi-shupatto` | 楽天アフィリエイト（マーナ シュパット 27L） | 土屋太鳳 エコバッグ |
| `rakuten-tochigi-feiler` | 楽天アフィリエイト（フェイラー ハイジ ハンカチ） | 土屋太鳳 ハンカチ |

差し替え時は `rel="noopener sponsored"` を残してください。

楽天アフィリエイトのID：`486257b3`（サイト「推しの愛用品ノート」を登録済み）。リンクは[楽天アフィリエイト](https://affiliate.rakuten.co.jp/)上部の「URLを入力してリンクを作成」で、リンクタイプ「リンクのみ」を選んで取得します（`hb.afl.rakuten.co.jp/hgc/...`）。

## 写真

本文の写真は Pexels の無料ストックフォトで、すべてイメージです（本人・商品の写真ではありません）。商品画像は各公式ページへのリンクで案内しています。写真を変更する場合は `_src/photos.py` の `PHOTOS` に Pexels の写真IDを追加して再生成します。

## 公開

`main` ブランチへ push すると GitHub Pages に反映されます（数十秒〜数分）。反映後は Search Console で sitemap を送信し、新規記事のインデックス登録を申請してください。
