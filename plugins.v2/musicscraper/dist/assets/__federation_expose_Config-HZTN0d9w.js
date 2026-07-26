import { r as importShared } from "./_virtual___federation_fn_import-ChPcBYrR.js";
//#region src/components/Config.vue?vue&type=script&setup=true&lang.ts
var { defineComponent: _defineComponent } = await importShared("vue");
var { resolveComponent: _resolveComponent, createVNode: _createVNode, withCtx: _withCtx, createTextVNode: _createTextVNode, createElementVNode: _createElementVNode, openBlock: _openBlock, createElementBlock: _createElementBlock } = await importShared("vue");
var _hoisted_1 = { class: "pa-4" };
var _hoisted_2 = { class: "d-flex ga-2 mt-4" };
var { ref, inject } = await importShared("vue");
//#endregion
//#region src/components/Config.vue
var Config_default = /* @__PURE__ */ _defineComponent({
	__name: "Config",
	props: {
		initialConfig: {
			type: Object,
			default: () => ({})
		},
		api: {
			type: Object,
			default: () => ({})
		}
	},
	emits: [
		"save",
		"close",
		"switch"
	],
	setup(__props, { emit: __emit }) {
		const props = __props;
		const emit = __emit;
		const toast = inject("moviepilot:toast", null);
		const config = ref({
			enabled: false,
			watch_enabled: false,
			netease_base: "",
			meting_base: "",
			netease_uid: "",
			music_library_dir: "",
			watch_subdir: "",
			navidrome_url: "",
			navidrome_username: "",
			navidrome_password: "",
			watch_cover: true,
			watch_lyrics: true,
			...props.initialConfig
		});
		function saveConfig() {
			emit("save", config.value);
			toast?.success("配置已保存");
		}
		return (_ctx, _cache) => {
			const _component_v_switch = _resolveComponent("v-switch");
			const _component_v_col = _resolveComponent("v-col");
			const _component_v_row = _resolveComponent("v-row");
			const _component_v_text_field = _resolveComponent("v-text-field");
			const _component_v_alert = _resolveComponent("v-alert");
			const _component_v_btn = _resolveComponent("v-btn");
			return _openBlock(), _createElementBlock("div", _hoisted_1, [
				_createVNode(_component_v_row, null, {
					default: _withCtx(() => [_createVNode(_component_v_col, {
						cols: "12",
						md: "4"
					}, {
						default: _withCtx(() => [_createVNode(_component_v_switch, {
							modelValue: config.value.enabled,
							"onUpdate:modelValue": _cache[0] || (_cache[0] = ($event) => config.value.enabled = $event),
							label: "启用插件",
							color: "primary"
						}, null, 8, ["modelValue"])]),
						_: 1
					}), _createVNode(_component_v_col, {
						cols: "12",
						md: "4"
					}, {
						default: _withCtx(() => [_createVNode(_component_v_switch, {
							modelValue: config.value.watch_enabled,
							"onUpdate:modelValue": _cache[1] || (_cache[1] = ($event) => config.value.watch_enabled = $event),
							label: "启用自动监控新文件",
							color: "primary"
						}, null, 8, ["modelValue"])]),
						_: 1
					})]),
					_: 1
				}),
				_createVNode(_component_v_row, null, {
					default: _withCtx(() => [_createVNode(_component_v_col, {
						cols: "12",
						md: "6"
					}, {
						default: _withCtx(() => [_createVNode(_component_v_text_field, {
							modelValue: config.value.netease_base,
							"onUpdate:modelValue": _cache[2] || (_cache[2] = ($event) => config.value.netease_base = $event),
							label: "网易云 API 代理地址",
							placeholder: "http://netease-api:3000"
						}, null, 8, ["modelValue"])]),
						_: 1
					}), _createVNode(_component_v_col, {
						cols: "12",
						md: "6"
					}, {
						default: _withCtx(() => [_createVNode(_component_v_text_field, {
							modelValue: config.value.meting_base,
							"onUpdate:modelValue": _cache[3] || (_cache[3] = ($event) => config.value.meting_base = $event),
							label: "Meting API 地址(QQ音乐/酷我音乐,可留空)",
							placeholder: "http://meting-api:80"
						}, null, 8, ["modelValue"])]),
						_: 1
					})]),
					_: 1
				}),
				_createVNode(_component_v_row, null, {
					default: _withCtx(() => [
						_createVNode(_component_v_col, {
							cols: "12",
							md: "4"
						}, {
							default: _withCtx(() => [_createVNode(_component_v_text_field, {
								modelValue: config.value.netease_uid,
								"onUpdate:modelValue": _cache[4] || (_cache[4] = ($event) => config.value.netease_uid = $event),
								label: "你的网易云 UID(用于歌单同步)"
							}, null, 8, ["modelValue"])]),
							_: 1
						}),
						_createVNode(_component_v_col, {
							cols: "12",
							md: "4"
						}, {
							default: _withCtx(() => [_createVNode(_component_v_text_field, {
								modelValue: config.value.music_library_dir,
								"onUpdate:modelValue": _cache[5] || (_cache[5] = ($event) => config.value.music_library_dir = $event),
								label: "音乐库根目录(容器内路径)",
								placeholder: "/music"
							}, null, 8, ["modelValue"])]),
							_: 1
						}),
						_createVNode(_component_v_col, {
							cols: "12",
							md: "4"
						}, {
							default: _withCtx(() => [_createVNode(_component_v_text_field, {
								modelValue: config.value.watch_subdir,
								"onUpdate:modelValue": _cache[6] || (_cache[6] = ($event) => config.value.watch_subdir = $event),
								label: "监控子目录(相对根目录,留空=全部)"
							}, null, 8, ["modelValue"])]),
							_: 1
						})
					]),
					_: 1
				}),
				_createVNode(_component_v_row, null, {
					default: _withCtx(() => [
						_createVNode(_component_v_col, {
							cols: "12",
							md: "4"
						}, {
							default: _withCtx(() => [_createVNode(_component_v_text_field, {
								modelValue: config.value.navidrome_url,
								"onUpdate:modelValue": _cache[7] || (_cache[7] = ($event) => config.value.navidrome_url = $event),
								label: "Navidrome 地址",
								placeholder: "https://music.example.com:9443"
							}, null, 8, ["modelValue"])]),
							_: 1
						}),
						_createVNode(_component_v_col, {
							cols: "12",
							md: "4"
						}, {
							default: _withCtx(() => [_createVNode(_component_v_text_field, {
								modelValue: config.value.navidrome_username,
								"onUpdate:modelValue": _cache[8] || (_cache[8] = ($event) => config.value.navidrome_username = $event),
								label: "Navidrome 用户名"
							}, null, 8, ["modelValue"])]),
							_: 1
						}),
						_createVNode(_component_v_col, {
							cols: "12",
							md: "4"
						}, {
							default: _withCtx(() => [_createVNode(_component_v_text_field, {
								modelValue: config.value.navidrome_password,
								"onUpdate:modelValue": _cache[9] || (_cache[9] = ($event) => config.value.navidrome_password = $event),
								label: "Navidrome 密码",
								type: "password"
							}, null, 8, ["modelValue"])]),
							_: 1
						})
					]),
					_: 1
				}),
				_createVNode(_component_v_row, null, {
					default: _withCtx(() => [_createVNode(_component_v_col, {
						cols: "12",
						md: "6"
					}, {
						default: _withCtx(() => [_createVNode(_component_v_switch, {
							modelValue: config.value.watch_cover,
							"onUpdate:modelValue": _cache[10] || (_cache[10] = ($event) => config.value.watch_cover = $event),
							label: "自动监控:刮封面",
							color: "primary"
						}, null, 8, ["modelValue"])]),
						_: 1
					}), _createVNode(_component_v_col, {
						cols: "12",
						md: "6"
					}, {
						default: _withCtx(() => [_createVNode(_component_v_switch, {
							modelValue: config.value.watch_lyrics,
							"onUpdate:modelValue": _cache[11] || (_cache[11] = ($event) => config.value.watch_lyrics = $event),
							label: "自动监控:刮歌词",
							color: "primary"
						}, null, 8, ["modelValue"])]),
						_: 1
					})]),
					_: 1
				}),
				_createVNode(_component_v_alert, {
					type: "info",
					variant: "tonal",
					class: "mt-2"
				}, {
					default: _withCtx(() => [..._cache[14] || (_cache[14] = [_createTextVNode(" 歌单同步/歌手头像需要 Navidrome 配置;封面/歌词刮削和自动监控只需要音乐库路径,和 Navidrome 无关。 保存后点插件卡片进入详情页,可以看到完整的操作界面(勾选歌单、搜索歌手头像、手动确认封面歌词等)。 ", -1)])]),
					_: 1
				}),
				_createElementVNode("div", _hoisted_2, [
					_createVNode(_component_v_btn, {
						color: "primary",
						onClick: saveConfig
					}, {
						default: _withCtx(() => [..._cache[15] || (_cache[15] = [_createTextVNode("保存配置", -1)])]),
						_: 1
					}),
					_createVNode(_component_v_btn, {
						variant: "text",
						onClick: _cache[12] || (_cache[12] = ($event) => emit("switch"))
					}, {
						default: _withCtx(() => [..._cache[16] || (_cache[16] = [_createTextVNode("查看详情页", -1)])]),
						_: 1
					}),
					_createVNode(_component_v_btn, {
						variant: "text",
						onClick: _cache[13] || (_cache[13] = ($event) => emit("close"))
					}, {
						default: _withCtx(() => [..._cache[17] || (_cache[17] = [_createTextVNode("关闭", -1)])]),
						_: 1
					})
				])
			]);
		};
	}
});
//#endregion
export { Config_default as default };
