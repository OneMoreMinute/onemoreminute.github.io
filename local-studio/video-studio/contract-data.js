/* Generated from schema and sample JSON. */
const UVT_DATA = {
  "requestSchema": {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": false,
    "required": [
      "schema",
      "requestId",
      "templateId",
      "series",
      "durationFrames",
      "topic",
      "episode",
      "sourceText",
      "sourceReference",
      "assets"
    ],
    "properties": {
      "schema": {
        "const": "uvt-request-v1"
      },
      "requestId": {
        "type": "string",
        "pattern": "^[a-z0-9][a-z0-9_-]{0,79}$"
      },
      "templateId": {
        "const": "omm-knowledge-v1"
      },
      "series": {
        "type": "string",
        "enum": [
          "english",
          "ai",
          "science",
          "business",
          "digital",
          "custom"
        ]
      },
      "durationFrames": {
        "type": "integer",
        "minimum": 900,
        "maximum": 2700
      },
      "topic": {
        "type": "string",
        "minLength": 1,
        "maxLength": 160
      },
      "episode": {
        "type": "string",
        "minLength": 1,
        "maxLength": 24
      },
      "sourceText": {
        "type": "string",
        "minLength": 1,
        "maxLength": 16000
      },
      "sourceReference": {
        "type": "string",
        "minLength": 0,
        "maxLength": 500
      },
      "assets": {
        "type": "array",
        "items": {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "id",
            "kind",
            "filename",
            "rights"
          ],
          "properties": {
            "id": {
              "type": "string",
              "pattern": "^[a-z0-9][a-z0-9_-]{0,79}$"
            },
            "kind": {
              "type": "string",
              "enum": [
                "image",
                "video"
              ]
            },
            "filename": {
              "type": "string",
              "minLength": 1,
              "maxLength": 180
            },
            "rights": {
              "type": "string",
              "minLength": 1,
              "maxLength": 200
            }
          }
        },
        "minItems": 0,
        "maxItems": 30
      }
    }
  },
  "planSchema": {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": false,
    "required": [
      "schema",
      "requestId",
      "templateId",
      "series",
      "durationFrames",
      "episode",
      "title",
      "description",
      "rights",
      "scenes"
    ],
    "properties": {
      "schema": {
        "const": "uvt-plan-v1"
      },
      "requestId": {
        "type": "string",
        "pattern": "^[a-z0-9][a-z0-9_-]{0,79}$"
      },
      "templateId": {
        "const": "omm-knowledge-v1"
      },
      "series": {
        "type": "string",
        "enum": [
          "english",
          "ai",
          "science",
          "business",
          "digital",
          "custom"
        ]
      },
      "durationFrames": {
        "type": "integer",
        "minimum": 900,
        "maximum": 2700
      },
      "episode": {
        "type": "string",
        "minLength": 1,
        "maxLength": 24
      },
      "title": {
        "type": "string",
        "minLength": 1,
        "maxLength": 100
      },
      "description": {
        "type": "string",
        "minLength": 1,
        "maxLength": 2000
      },
      "rights": {
        "const": "素材與引用之公開利用權待人工確認；旁白與畫面尚待驗收"
      },
      "scenes": {
        "type": "array",
        "items": {
          "type": "object",
          "additionalProperties": false,
          "required": [
            "id",
            "startFrame",
            "endFrame",
            "kind",
            "heading",
            "lines",
            "narration",
            "visualAssetId"
          ],
          "properties": {
            "id": {
              "type": "integer",
              "minimum": 1,
              "maximum": 12
            },
            "startFrame": {
              "type": "integer",
              "minimum": 0,
              "maximum": 2699
            },
            "endFrame": {
              "type": "integer",
              "minimum": 1,
              "maximum": 2700
            },
            "kind": {
              "type": "string",
              "enum": [
                "hook",
                "demonstrate",
                "explain",
                "apply",
                "quiz",
                "answer",
                "outro"
              ]
            },
            "heading": {
              "type": "string",
              "minLength": 1,
              "maxLength": 48
            },
            "lines": {
              "type": "array",
              "items": {
                "type": "object",
                "additionalProperties": false,
                "required": [
                  "text",
                  "role"
                ],
                "properties": {
                  "text": {
                    "type": "string",
                    "minLength": 1,
                    "maxLength": 180
                  },
                  "role": {
                    "type": "string",
                    "enum": [
                      "primary",
                      "secondary",
                      "highlight",
                      "option",
                      "answer"
                    ]
                  },
                  "highlightText": {
                    "type": "string",
                    "minLength": 1,
                    "maxLength": 240
                  }
                }
              },
              "minItems": 1,
              "maxItems": 7
            },
            "narration": {
              "type": "string",
              "minLength": 1,
              "maxLength": 550
            },
            "visualAssetId": {
              "anyOf": [
                {
                  "type": "string",
                  "pattern": "^[a-z0-9][a-z0-9_-]{0,79}$"
                },
                {
                  "type": "null"
                }
              ]
            },
            "focusRect": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "x",
                "y",
                "width",
                "height"
              ],
              "properties": {
                "x": {
                  "type": "integer",
                  "minimum": 0,
                  "maximum": 10000
                },
                "y": {
                  "type": "integer",
                  "minimum": 0,
                  "maximum": 10000
                },
                "width": {
                  "type": "integer",
                  "minimum": 1,
                  "maximum": 10000
                },
                "height": {
                  "type": "integer",
                  "minimum": 1,
                  "maximum": 10000
                }
              }
            },
            "focusContext": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "x",
                "y",
                "width",
                "height"
              ],
              "properties": {
                "x": {
                  "type": "integer",
                  "minimum": 0,
                  "maximum": 10000
                },
                "y": {
                  "type": "integer",
                  "minimum": 0,
                  "maximum": 10000
                },
                "width": {
                  "type": "integer",
                  "minimum": 1,
                  "maximum": 10000
                },
                "height": {
                  "type": "integer",
                  "minimum": 1,
                  "maximum": 10000
                }
              }
            }
          }
        },
        "minItems": 3,
        "maxItems": 12
      }
    }
  },
  "template": {
    "id": "omm-knowledge-v1",
    "version": "1.0.0",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "palette": {
      "background": "#111b2d",
      "primary": "#f4f7ff",
      "accent": "#ffd451",
      "secondary": "#b7c6de",
      "answer": "#85cfa8"
    },
    "safeAreaDesignPx": {
      "left": 90,
      "right": 180,
      "top": 180,
      "bottom": 300
    },
    "layoutPolicy": "固定品牌頁首、進度、正文與頁尾；角色映射字級及配色；適應內容而非允許 AI 任意座標。安全邊界為初版設計值，須以實際 Shorts/CapCut 驗收。",
    "motionPolicy": "由未來 renderer 依場景種類套用固定轉場與高亮；本版不渲染。",
    "audioPolicy": "每段旁白為文字；實際錄音、語速及同步需人工驗收。"
  },
  "english": {
    "request": {
      "schema": "uvt-request-v1",
      "requestId": "real-english-ep001",
      "templateId": "omm-knowledge-v1",
      "series": "english",
      "durationFrames": 1470,
      "topic": "Look on the bright side.（往好處想）",
      "episode": "EP001",
      "sourceText": "I still think there's risk associated with AI and robots. It's not zero. Um, I' I guess I've come to my my sort of philosophical conclusion is to look on the bright side.\n我仍然認為 AI 和機器人伴隨著風險，並不是零。嗯，我想我得到的某種哲學結論，就是要往好的方面看。\n片語：look on the bright side = 往好處想。原片未核音，不使用原始影音。",
      "sourceReference": "course:elon-musk-ai-human-control / lesson:10 / https://www.youtube.com/watch?v=1X-rr1DKSbY",
      "assets": []
    },
    "plan": {
      "schema": "uvt-plan-v1",
      "requestId": "real-english-ep001",
      "templateId": "omm-knowledge-v1",
      "series": "english",
      "durationFrames": 1470,
      "episode": "EP001",
      "title": "「往好處想」英文怎麼說？｜REAL ENGLISH EP001 #Shorts",
      "description": "今日片語：Look on the bright side. 往好處想。透過頻道首頁進入再學一分鐘互動學習網站。來源：The Economist 訪談教材第10段；未使用原片影音。",
      "rights": "素材與引用之公開利用權待人工確認；旁白與畫面尚待驗收",
      "scenes": [
        {
          "id": 1,
          "startFrame": 0,
          "endFrame": 150,
          "kind": "hook",
          "heading": "今日片語",
          "lines": [
            {
              "text": "往好處想",
              "role": "primary"
            },
            {
              "text": "英文怎麼說？",
              "role": "highlight"
            },
            {
              "text": "一分鐘，學會日常實用片語。",
              "role": "secondary"
            },
            {
              "text": "馬斯克談 AI · The Economist 訪談素材",
              "role": "secondary"
            }
          ],
          "narration": "往好處想，英文怎麼說？馬斯克談 AI 時用過這個片語。",
          "visualAssetId": null
        },
        {
          "id": 2,
          "startFrame": 150,
          "endFrame": 360,
          "kind": "demonstrate",
          "heading": "01 / 英文朗讀",
          "lines": [
            {
              "text": "Look on the",
              "role": "primary"
            },
            {
              "text": "bright side.",
              "role": "highlight"
            },
            {
              "text": "/lʊk ɑn ðə braɪt saɪd/",
              "role": "secondary"
            },
            {
              "text": "跟著念兩次",
              "role": "secondary"
            }
          ],
          "narration": "Look on the bright side. Look on the bright side.",
          "visualAssetId": null
        },
        {
          "id": 3,
          "startFrame": 360,
          "endFrame": 660,
          "kind": "explain",
          "heading": "02 / 片語解析",
          "lines": [
            {
              "text": "bright side",
              "role": "highlight"
            },
            {
              "text": "事情好的一面",
              "role": "secondary"
            },
            {
              "text": "look on the bright side",
              "role": "highlight"
            },
            {
              "text": "往好處想",
              "role": "primary"
            },
            {
              "text": "即使遇到不順利的事，仍試著看見正面的一面。",
              "role": "secondary"
            }
          ],
          "narration": "Bright side 是事情好的一面。Look on the bright side，就是往好處想，不是叫你看著亮的地方。",
          "visualAssetId": null
        },
        {
          "id": 4,
          "startFrame": 660,
          "endFrame": 930,
          "kind": "apply",
          "heading": "03 / 生活應用",
          "lines": [
            {
              "text": "事情不如預期時…",
              "role": "secondary"
            },
            {
              "text": "Things didn't go as planned, but",
              "role": "primary"
            },
            {
              "text": "look on the bright side.",
              "role": "highlight"
            },
            {
              "text": "事情沒有照計畫進行，但往好處想吧。",
              "role": "secondary"
            }
          ],
          "narration": "例如，事情不如預期時，你可以說：Things didn’t go as planned, but look on the bright side.",
          "visualAssetId": null
        },
        {
          "id": 5,
          "startFrame": 930,
          "endFrame": 1230,
          "kind": "quiz",
          "heading": "04 / 今日測驗",
          "lines": [
            {
              "text": "往好處想，哪一句才對？",
              "role": "primary"
            },
            {
              "text": "A. Look in the bright side.",
              "role": "option"
            },
            {
              "text": "B. Look on the bright side.",
              "role": "option"
            },
            {
              "text": "先想一下，再看答案。",
              "role": "secondary"
            }
          ],
          "narration": "考考你，往好處想，是 A，還是 B？",
          "visualAssetId": null
        },
        {
          "id": 6,
          "startFrame": 1230,
          "endFrame": 1470,
          "kind": "answer",
          "heading": "05 / 今日答案",
          "lines": [
            {
              "text": "往好處想，哪一句才對？",
              "role": "primary"
            },
            {
              "text": "A. Look in the bright side.",
              "role": "option"
            },
            {
              "text": "B. Look on the bright side.",
              "role": "answer"
            },
            {
              "text": "答案 B",
              "role": "answer"
            },
            {
              "text": "完整訪談・互動英文教材",
              "role": "secondary"
            }
          ],
          "narration": "答案是 B，Look on the bright side。到再學一分鐘網站，練習完整訪談。",
          "visualAssetId": null
        }
      ]
    }
  },
  "science": {
    "request": {
      "schema": "uvt-request-v1",
      "requestId": "science-demo-001",
      "templateId": "omm-knowledge-v1",
      "series": "science",
      "durationFrames": 900,
      "topic": "為什麼冰會浮在水面？",
      "episode": "DEMO001",
      "sourceText": "一般壓力下，水結冰形成較疏鬆的晶體結構；冰的密度低於液態水，因此浮起來。示範使用一杯水與冰塊。",
      "sourceReference": "自撰科學示例，非既有網站教材",
      "assets": [
        {
          "id": "ice-photo",
          "kind": "image",
          "filename": "ice.jpg",
          "rights": "示意檔名；未提供實際圖片，需自行拍攝或確認權利"
        }
      ]
    },
    "plan": {
      "schema": "uvt-plan-v1",
      "requestId": "science-demo-001",
      "templateId": "omm-knowledge-v1",
      "series": "science",
      "durationFrames": 900,
      "episode": "DEMO001",
      "title": "冰塊為什麼浮在水面？｜科學小知識 #Shorts",
      "description": "自撰科學示例。",
      "rights": "素材與引用之公開利用權待人工確認；旁白與畫面尚待驗收",
      "scenes": [
        {
          "id": 1,
          "startFrame": 0,
          "endFrame": 150,
          "kind": "hook",
          "heading": "觀察一下",
          "lines": [
            {
              "text": "冰為什麼浮在水上？",
              "role": "primary"
            }
          ],
          "narration": "你有沒有注意過，冰塊總是浮在水面？",
          "visualAssetId": null
        },
        {
          "id": 2,
          "startFrame": 150,
          "endFrame": 450,
          "kind": "explain",
          "heading": "密度是關鍵",
          "lines": [
            {
              "text": "冰的密度比液態水小",
              "role": "highlight"
            },
            {
              "text": "結冰時，水分子形成較疏鬆的晶體結構。",
              "role": "secondary"
            }
          ],
          "narration": "水結冰時，分子形成比較疏鬆的結構，所以同樣質量的冰，體積比水大，密度比較小。",
          "visualAssetId": null
        },
        {
          "id": 3,
          "startFrame": 450,
          "endFrame": 750,
          "kind": "demonstrate",
          "heading": "自己試試",
          "lines": [
            {
              "text": "把冰塊放進水杯",
              "role": "primary"
            },
            {
              "text": "觀察冰塊浮在水面",
              "role": "secondary"
            }
          ],
          "narration": "把一塊冰放入水杯，觀察它是不是浮在水面。",
          "visualAssetId": "ice-photo"
        },
        {
          "id": 4,
          "startFrame": 750,
          "endFrame": 900,
          "kind": "outro",
          "heading": "再學一分鐘",
          "lines": [
            {
              "text": "今天學會：密度與浮沉",
              "role": "highlight"
            }
          ],
          "narration": "每天多學一點，讓未來多一種可能。",
          "visualAssetId": null
        }
      ]
    }
  }
};
if(typeof module!=="undefined") module.exports=UVT_DATA;
