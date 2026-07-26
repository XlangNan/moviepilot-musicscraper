import { r as importShared } from "./_virtual___federation_fn_import-ChPcBYrR.js";
//#region src/components/AppPage.vue?vue&type=script&setup=true&lang.ts
var { defineComponent: _defineComponent } = await importShared("vue");
var { createElementVNode: _createElementVNode, createTextVNode: _createTextVNode, resolveComponent: _resolveComponent, withCtx: _withCtx, createVNode: _createVNode, renderList: _renderList, Fragment: _Fragment, openBlock: _openBlock, createElementBlock: _createElementBlock, toDisplayString: _toDisplayString, createBlock: _createBlock, createCommentVNode: _createCommentVNode } = await importShared("vue");
var _hoisted_1 = { class: "pa-4" };
var _hoisted_2 = { class: "d-flex ga-2 align-center mb-3" };
var _hoisted_3 = {
	key: 2,
	class: "mt-4"
};
var _hoisted_4 = { class: "d-flex ga-2 align-center mb-3 flex-wrap" };
var _hoisted_5 = { class: "d-flex align-center ga-3" };
var _hoisted_6 = { class: "flex-grow-1" };
var _hoisted_7 = { class: "text-medium-emphasis" };
var _hoisted_8 = {
	key: 0,
	class: "d-flex ga-2 flex-wrap mt-2 mb-2"
};
var _hoisted_9 = { class: "text-caption mt-1" };
var _hoisted_10 = { class: "d-flex ga-2 flex-wrap mt-2" };
var _hoisted_11 = { class: "text-caption mt-1" };
var _hoisted_12 = { class: "text-caption text-medium-emphasis" };
var { ref, inject, onMounted } = await importShared("vue");
//#endregion
//#region src/components/AppPage.vue
var AppPage_default = /* @__PURE__ */ _defineComponent({
	__name: "AppPage",
	props: {
		api: {
			type: Object,
			default: () => ({})
		},
		nativeSubscribe: {
			type: Function,
			default: null
		},
		navKey: {
			type: String,
			default: "main"
		},
		pluginId: {
			type: String,
			default: ""
		}
	},
	emits: ["action"],
	setup(__props, { emit: __emit }) {
		const props = __props;
		const toast = inject("moviepilot:toast", null);
		const tab = ref("playlists");
		function apiGet(path, params) {
			return props.api.get(`plugin/MusicScraper/${path}`, { params });
		}
		function apiPost(path, data) {
			return props.api.post(`plugin/MusicScraper/${path}`, data);
		}
		function showError(e) {
			const msg = e?.response?.data?.message || e?.message || String(e);
			toast?.error(msg);
		}
		const playlists = ref([]);
		const selectedPlaylists = ref([]);
		const playlistsLoading = ref(false);
		const dryRun = ref(true);
		const syncResults = ref([]);
		async function loadPlaylists() {
			playlistsLoading.value = true;
			try {
				const res = await apiGet("playlists");
				if (res?.success) playlists.value = res.playlists;
				else toast?.error(res?.message || "获取歌单失败");
			} catch (e) {
				showError(e);
			} finally {
				playlistsLoading.value = false;
			}
		}
		async function syncSelectedPlaylists() {
			if (selectedPlaylists.value.length === 0) {
				toast?.warning("请至少勾选一个歌单");
				return;
			}
			try {
				const res = await apiPost("sync_playlists", {
					playlist_ids: selectedPlaylists.value,
					dry_run: dryRun.value
				});
				syncResults.value = res?.playlists || [];
				toast?.success(dryRun.value ? "预览完成" : "同步完成");
			} catch (e) {
				showError(e);
			}
		}
		const artists = ref([]);
		const artistsLoading = ref(false);
		const artistOnlyMissing = ref(true);
		const artistNameFilter = ref("");
		const artistCandidates = ref({});
		const artistSearchingId = ref(null);
		async function loadArtists() {
			artistsLoading.value = true;
			try {
				const res = await apiGet("artists");
				if (res?.success) artists.value = res.artists;
				else toast?.error(res?.message || "获取歌手列表失败");
			} catch (e) {
				showError(e);
			} finally {
				artistsLoading.value = false;
			}
		}
		function visibleArtists() {
			return artists.value.filter((a) => {
				if (artistOnlyMissing.value && a.hasImage) return false;
				if (artistNameFilter.value && !a.name.includes(artistNameFilter.value)) return false;
				return true;
			});
		}
		async function searchArtist(artist) {
			artistSearchingId.value = artist.id;
			try {
				const res = await apiGet("artist_search", { name: artist.name });
				if (res?.success) artistCandidates.value = {
					...artistCandidates.value,
					[artist.id]: res.artists
				};
				else toast?.error(res?.message || "搜索失败");
			} catch (e) {
				showError(e);
			}
		}
		async function saveArtistImage(artist, candidate) {
			try {
				const res = await apiPost("artist_image_save", {
					artist_name: artist.name,
					image_url: candidate.imageUrl
				});
				if (res?.success) {
					artist.hasImage = true;
					toast?.success("保存成功");
					delete artistCandidates.value[artist.id];
				} else toast?.error(res?.message || "保存失败");
			} catch (e) {
				showError(e);
			}
		}
		const scanSubDir = ref("");
		const scanCover = ref(true);
		const scanLyrics = ref(true);
		const scanOverwrite = ref(false);
		const scanRunning = ref(false);
		const scanResult = ref(null);
		const needManual = ref([]);
		async function runScan() {
			scanRunning.value = true;
			scanResult.value = null;
			try {
				const res = await apiPost("scan", {
					sub_dir: scanSubDir.value,
					cover: scanCover.value,
					lyrics: scanLyrics.value,
					overwrite: scanOverwrite.value
				});
				if (res?.success) {
					scanResult.value = res;
					needManual.value = [];
					toast?.success(`扫描完成:处理 ${res.processed} 首`);
				} else toast?.error(res?.message || "扫描失败");
			} catch (e) {
				showError(e);
			} finally {
				scanRunning.value = false;
			}
		}
		const manualPath = ref("");
		const manualSource = ref("netease");
		const manualKeyword = ref("");
		const manualCandidates = ref([]);
		const manualSearching = ref(false);
		async function searchManualSong() {
			if (!manualKeyword.value) {
				toast?.warning("请输入搜索关键词");
				return;
			}
			manualSearching.value = true;
			try {
				const res = await apiGet("song_search", {
					source: manualSource.value,
					keyword: manualKeyword.value
				});
				if (res?.success) manualCandidates.value = res.songs;
				else toast?.error(res?.message || "搜索失败");
			} catch (e) {
				showError(e);
			} finally {
				manualSearching.value = false;
			}
		}
		async function applyManualCandidate(candidate) {
			if (!manualPath.value) {
				toast?.warning("请先填写文件绝对路径");
				return;
			}
			try {
				const res = await apiPost("scrape_song", {
					path: manualPath.value,
					candidate,
					cover: scanCover.value,
					lyrics: scanLyrics.value
				});
				if (res?.success) toast?.success(`已应用(封面${res.coverDone ? "✓" : "✗"} 歌词${res.lyricDone ? "✓" : "✗"})`);
				else toast?.error(res?.message || "应用失败");
			} catch (e) {
				showError(e);
			}
		}
		const watchStatus = ref(null);
		async function loadWatchStatus() {
			try {
				watchStatus.value = await apiGet("watch_status");
			} catch (e) {
				showError(e);
			}
		}
		onMounted(() => {
			loadWatchStatus();
		});
		return (_ctx, _cache) => {
			const _component_v_tab = _resolveComponent("v-tab");
			const _component_v_tabs = _resolveComponent("v-tabs");
			const _component_v_btn = _resolveComponent("v-btn");
			const _component_v_switch = _resolveComponent("v-switch");
			const _component_v_spacer = _resolveComponent("v-spacer");
			const _component_v_checkbox_btn = _resolveComponent("v-checkbox-btn");
			const _component_v_table = _resolveComponent("v-table");
			const _component_v_alert = _resolveComponent("v-alert");
			const _component_v_window_item = _resolveComponent("v-window-item");
			const _component_v_text_field = _resolveComponent("v-text-field");
			const _component_v_chip = _resolveComponent("v-chip");
			const _component_v_img = _resolveComponent("v-img");
			const _component_v_card = _resolveComponent("v-card");
			const _component_v_divider = _resolveComponent("v-divider");
			const _component_v_col = _resolveComponent("v-col");
			const _component_v_row = _resolveComponent("v-row");
			const _component_v_select = _resolveComponent("v-select");
			const _component_v_window = _resolveComponent("v-window");
			return _openBlock(), _createElementBlock("div", _hoisted_1, [
				_cache[30] || (_cache[30] = _createElementVNode("div", { class: "text-h6 mb-4" }, "网易云音乐库工具箱", -1)),
				_createVNode(_component_v_tabs, {
					modelValue: tab.value,
					"onUpdate:modelValue": _cache[0] || (_cache[0] = ($event) => tab.value = $event),
					color: "primary"
				}, {
					default: _withCtx(() => [
						_createVNode(_component_v_tab, { value: "playlists" }, {
							default: _withCtx(() => [..._cache[12] || (_cache[12] = [_createTextVNode("歌单同步", -1)])]),
							_: 1
						}),
						_createVNode(_component_v_tab, { value: "artists" }, {
							default: _withCtx(() => [..._cache[13] || (_cache[13] = [_createTextVNode("歌手头像", -1)])]),
							_: 1
						}),
						_createVNode(_component_v_tab, { value: "scrape" }, {
							default: _withCtx(() => [..._cache[14] || (_cache[14] = [_createTextVNode("封面/歌词刮削", -1)])]),
							_: 1
						}),
						_createVNode(_component_v_tab, { value: "watch" }, {
							default: _withCtx(() => [..._cache[15] || (_cache[15] = [_createTextVNode("自动监控", -1)])]),
							_: 1
						})
					]),
					_: 1
				}, 8, ["modelValue"]),
				_createVNode(_component_v_window, {
					modelValue: tab.value,
					"onUpdate:modelValue": _cache[11] || (_cache[11] = ($event) => tab.value = $event),
					class: "mt-4"
				}, {
					default: _withCtx(() => [
						_createVNode(_component_v_window_item, { value: "playlists" }, {
							default: _withCtx(() => [
								_createElementVNode("div", _hoisted_2, [
									_createVNode(_component_v_btn, {
										color: "primary",
										loading: playlistsLoading.value,
										onClick: loadPlaylists
									}, {
										default: _withCtx(() => [..._cache[16] || (_cache[16] = [_createTextVNode("加载我的歌单", -1)])]),
										_: 1
									}, 8, ["loading"]),
									_createVNode(_component_v_switch, {
										modelValue: dryRun.value,
										"onUpdate:modelValue": _cache[1] || (_cache[1] = ($event) => dryRun.value = $event),
										label: "仅预览(不创建播放列表)",
										"hide-details": "",
										density: "compact"
									}, null, 8, ["modelValue"]),
									_createVNode(_component_v_spacer),
									_createVNode(_component_v_btn, {
										color: "secondary",
										onClick: syncSelectedPlaylists
									}, {
										default: _withCtx(() => [..._cache[17] || (_cache[17] = [_createTextVNode("同步选中的歌单", -1)])]),
										_: 1
									})
								]),
								playlists.value.length ? (_openBlock(), _createBlock(_component_v_table, { key: 0 }, {
									default: _withCtx(() => [_cache[18] || (_cache[18] = _createElementVNode("thead", null, [_createElementVNode("tr", null, [
										_createElementVNode("th", { style: { "width": "40px" } }),
										_createElementVNode("th", null, "歌单名"),
										_createElementVNode("th", null, "曲目数"),
										_createElementVNode("th", null, "类型")
									])], -1)), _createElementVNode("tbody", null, [(_openBlock(true), _createElementBlock(_Fragment, null, _renderList(playlists.value, (p) => {
										return _openBlock(), _createElementBlock("tr", { key: p.id }, [
											_createElementVNode("td", null, [_createVNode(_component_v_checkbox_btn, {
												"model-value": selectedPlaylists.value.includes(String(p.id)),
												"onUpdate:modelValue": (v) => {
													if (v) selectedPlaylists.value.push(String(p.id));
													else selectedPlaylists.value = selectedPlaylists.value.filter((id) => id !== String(p.id));
												}
											}, null, 8, ["model-value", "onUpdate:modelValue"])]),
											_createElementVNode("td", null, _toDisplayString(p.name), 1),
											_createElementVNode("td", null, _toDisplayString(p.trackCount), 1),
											_createElementVNode("td", null, _toDisplayString(p.mine ? "创建" : "收藏"), 1)
										]);
									}), 128))])]),
									_: 1
								})) : (_openBlock(), _createBlock(_component_v_alert, {
									key: 1,
									type: "info",
									variant: "tonal"
								}, {
									default: _withCtx(() => [..._cache[19] || (_cache[19] = [_createTextVNode("点上面按钮加载歌单列表", -1)])]),
									_: 1
								})),
								syncResults.value.length ? (_openBlock(), _createElementBlock("div", _hoisted_3, [_cache[21] || (_cache[21] = _createElementVNode("div", { class: "text-subtitle-1 mb-2" }, "同步结果", -1)), _createVNode(_component_v_table, null, {
									default: _withCtx(() => [_cache[20] || (_cache[20] = _createElementVNode("thead", null, [_createElementVNode("tr", null, [
										_createElementVNode("th", null, "歌单"),
										_createElementVNode("th", null, "总曲目"),
										_createElementVNode("th", null, "已匹配"),
										_createElementVNode("th", null, "状态")
									])], -1)), _createElementVNode("tbody", null, [(_openBlock(true), _createElementBlock(_Fragment, null, _renderList(syncResults.value, (r) => {
										return _openBlock(), _createElementBlock("tr", { key: r.playlistId }, [
											_createElementVNode("td", null, _toDisplayString(r.playlistName || r.playlistId), 1),
											_createElementVNode("td", null, _toDisplayString(r.total ?? "-"), 1),
											_createElementVNode("td", null, _toDisplayString(r.matchedCount ?? "-"), 1),
											_createElementVNode("td", null, _toDisplayString(r.error ? "出错: " + r.error : r.dryRun ? "预览" : r.created ? "已创建" : "未创建"), 1)
										]);
									}), 128))])]),
									_: 1
								})])) : _createCommentVNode("", true)
							]),
							_: 1
						}),
						_createVNode(_component_v_window_item, { value: "artists" }, {
							default: _withCtx(() => [_createElementVNode("div", _hoisted_4, [
								_createVNode(_component_v_btn, {
									color: "primary",
									loading: artistsLoading.value,
									onClick: loadArtists
								}, {
									default: _withCtx(() => [..._cache[22] || (_cache[22] = [_createTextVNode("加载歌手列表", -1)])]),
									_: 1
								}, 8, ["loading"]),
								_createVNode(_component_v_text_field, {
									modelValue: artistNameFilter.value,
									"onUpdate:modelValue": _cache[2] || (_cache[2] = ($event) => artistNameFilter.value = $event),
									label: "按名字过滤",
									density: "compact",
									"hide-details": "",
									style: { "max-width": "220px" }
								}, null, 8, ["modelValue"]),
								_createVNode(_component_v_switch, {
									modelValue: artistOnlyMissing.value,
									"onUpdate:modelValue": _cache[3] || (_cache[3] = ($event) => artistOnlyMissing.value = $event),
									label: "只看未保存的",
									"hide-details": "",
									density: "compact"
								}, null, 8, ["modelValue"])
							]), (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(visibleArtists(), (artist) => {
								return _openBlock(), _createElementBlock("div", {
									key: artist.id,
									class: "mb-2"
								}, [
									_createElementVNode("div", _hoisted_5, [
										_createElementVNode("span", _hoisted_6, [_createTextVNode(_toDisplayString(artist.name) + " ", 1), _createElementVNode("span", _hoisted_7, "(" + _toDisplayString(artist.albumCount) + " 张专辑)", 1)]),
										_createVNode(_component_v_chip, {
											size: "small",
											color: artist.hasImage ? "success" : "warning"
										}, {
											default: _withCtx(() => [_createTextVNode(_toDisplayString(artist.hasImage ? "已保存" : "未保存"), 1)]),
											_: 2
										}, 1032, ["color"]),
										_createVNode(_component_v_btn, {
											size: "small",
											variant: "text",
											onClick: ($event) => searchArtist(artist)
										}, {
											default: _withCtx(() => [..._cache[23] || (_cache[23] = [_createTextVNode("搜索头像", -1)])]),
											_: 1
										}, 8, ["onClick"])
									]),
									artistCandidates.value[artist.id] ? (_openBlock(), _createElementBlock("div", _hoisted_8, [(_openBlock(true), _createElementBlock(_Fragment, null, _renderList(artistCandidates.value[artist.id], (c) => {
										return _openBlock(), _createBlock(_component_v_card, {
											key: c.id,
											width: "90",
											class: "pa-1 text-center",
											style: { "cursor": "pointer" },
											onClick: ($event) => saveArtistImage(artist, c)
										}, {
											default: _withCtx(() => [_createVNode(_component_v_img, {
												src: c.imageUrl,
												width: "64",
												height: "64",
												class: "mx-auto rounded-circle",
												cover: ""
											}, null, 8, ["src"]), _createElementVNode("div", _hoisted_9, _toDisplayString(c.name), 1)]),
											_: 2
										}, 1032, ["onClick"]);
									}), 128))])) : _createCommentVNode("", true),
									_createVNode(_component_v_divider, { class: "mt-2" })
								]);
							}), 128))]),
							_: 1
						}),
						_createVNode(_component_v_window_item, { value: "scrape" }, {
							default: _withCtx(() => [
								_createVNode(_component_v_alert, {
									type: "warning",
									variant: "tonal",
									class: "mb-3"
								}, {
									default: _withCtx(() => [..._cache[24] || (_cache[24] = [_createTextVNode("会直接修改音频文件,正式批量跑之前请先备份", -1)])]),
									_: 1
								}),
								_createVNode(_component_v_row, null, {
									default: _withCtx(() => [
										_createVNode(_component_v_col, {
											cols: "12",
											md: "4"
										}, {
											default: _withCtx(() => [_createVNode(_component_v_text_field, {
												modelValue: scanSubDir.value,
												"onUpdate:modelValue": _cache[4] || (_cache[4] = ($event) => scanSubDir.value = $event),
												label: "扫描子目录(留空=全部)",
												density: "compact"
											}, null, 8, ["modelValue"])]),
											_: 1
										}),
										_createVNode(_component_v_col, {
											cols: "12",
											md: "2"
										}, {
											default: _withCtx(() => [_createVNode(_component_v_switch, {
												modelValue: scanCover.value,
												"onUpdate:modelValue": _cache[5] || (_cache[5] = ($event) => scanCover.value = $event),
												label: "刮封面",
												density: "compact",
												"hide-details": ""
											}, null, 8, ["modelValue"])]),
											_: 1
										}),
										_createVNode(_component_v_col, {
											cols: "12",
											md: "2"
										}, {
											default: _withCtx(() => [_createVNode(_component_v_switch, {
												modelValue: scanLyrics.value,
												"onUpdate:modelValue": _cache[6] || (_cache[6] = ($event) => scanLyrics.value = $event),
												label: "刮歌词",
												density: "compact",
												"hide-details": ""
											}, null, 8, ["modelValue"])]),
											_: 1
										}),
										_createVNode(_component_v_col, {
											cols: "12",
											md: "2"
										}, {
											default: _withCtx(() => [_createVNode(_component_v_switch, {
												modelValue: scanOverwrite.value,
												"onUpdate:modelValue": _cache[7] || (_cache[7] = ($event) => scanOverwrite.value = $event),
												label: "覆盖已有",
												density: "compact",
												"hide-details": ""
											}, null, 8, ["modelValue"])]),
											_: 1
										}),
										_createVNode(_component_v_col, {
											cols: "12",
											md: "2"
										}, {
											default: _withCtx(() => [_createVNode(_component_v_btn, {
												color: "primary",
												loading: scanRunning.value,
												block: "",
												onClick: runScan
											}, {
												default: _withCtx(() => [..._cache[25] || (_cache[25] = [_createTextVNode("开始扫描", -1)])]),
												_: 1
											}, 8, ["loading"])]),
											_: 1
										})
									]),
									_: 1
								}),
								scanResult.value ? (_openBlock(), _createBlock(_component_v_alert, {
									key: 0,
									type: "success",
									variant: "tonal",
									class: "mt-2"
								}, {
									default: _withCtx(() => [_createTextVNode(" 处理 " + _toDisplayString(scanResult.value.processed) + " 首 · 封面成功 " + _toDisplayString(scanResult.value.savedCover) + " · 歌词成功 " + _toDisplayString(scanResult.value.savedLyric) + " · 跳过 " + _toDisplayString(scanResult.value.skipped) + " · 需人工确认 " + _toDisplayString(scanResult.value.needManualCount) + " · 出错 " + _toDisplayString(scanResult.value.errors?.length || 0), 1)]),
									_: 1
								})) : _createCommentVNode("", true),
								_createVNode(_component_v_divider, { class: "my-4" }),
								_cache[27] || (_cache[27] = _createElementVNode("div", { class: "text-subtitle-1 mb-2" }, "单曲手动搜索确认", -1)),
								_createVNode(_component_v_row, null, {
									default: _withCtx(() => [
										_createVNode(_component_v_col, {
											cols: "12",
											md: "4"
										}, {
											default: _withCtx(() => [_createVNode(_component_v_text_field, {
												modelValue: manualPath.value,
												"onUpdate:modelValue": _cache[8] || (_cache[8] = ($event) => manualPath.value = $event),
												label: "歌曲文件绝对路径",
												density: "compact"
											}, null, 8, ["modelValue"])]),
											_: 1
										}),
										_createVNode(_component_v_col, {
											cols: "12",
											md: "3"
										}, {
											default: _withCtx(() => [_createVNode(_component_v_select, {
												modelValue: manualSource.value,
												"onUpdate:modelValue": _cache[9] || (_cache[9] = ($event) => manualSource.value = $event),
												items: [
													{
														title: "网易云",
														value: "netease"
													},
													{
														title: "QQ音乐",
														value: "tencent"
													},
													{
														title: "酷我音乐",
														value: "kuwo"
													}
												],
												"item-title": "title",
												"item-value": "value",
												label: "来源",
												density: "compact"
											}, null, 8, ["modelValue"])]),
											_: 1
										}),
										_createVNode(_component_v_col, {
											cols: "12",
											md: "3"
										}, {
											default: _withCtx(() => [_createVNode(_component_v_text_field, {
												modelValue: manualKeyword.value,
												"onUpdate:modelValue": _cache[10] || (_cache[10] = ($event) => manualKeyword.value = $event),
												label: "搜索关键词(歌名 歌手)",
												density: "compact"
											}, null, 8, ["modelValue"])]),
											_: 1
										}),
										_createVNode(_component_v_col, {
											cols: "12",
											md: "2"
										}, {
											default: _withCtx(() => [_createVNode(_component_v_btn, {
												color: "primary",
												loading: manualSearching.value,
												block: "",
												onClick: searchManualSong
											}, {
												default: _withCtx(() => [..._cache[26] || (_cache[26] = [_createTextVNode("搜索", -1)])]),
												_: 1
											}, 8, ["loading"])]),
											_: 1
										})
									]),
									_: 1
								}),
								_createElementVNode("div", _hoisted_10, [(_openBlock(true), _createElementBlock(_Fragment, null, _renderList(manualCandidates.value, (c, idx) => {
									return _openBlock(), _createBlock(_component_v_card, {
										key: idx,
										width: "110",
										class: "pa-2 text-center",
										style: { "cursor": "pointer" },
										onClick: ($event) => applyManualCandidate(c)
									}, {
										default: _withCtx(() => [
											c.picUrl ? (_openBlock(), _createBlock(_component_v_img, {
												key: 0,
												src: c.picUrl,
												width: "70",
												height: "70",
												class: "mx-auto",
												cover: ""
											}, null, 8, ["src"])) : _createCommentVNode("", true),
											_createElementVNode("div", _hoisted_11, _toDisplayString(c.name), 1),
											_createElementVNode("div", _hoisted_12, _toDisplayString((c.artists || []).join("/")), 1)
										]),
										_: 2
									}, 1032, ["onClick"]);
								}), 128))])
							]),
							_: 1
						}),
						_createVNode(_component_v_window_item, { value: "watch" }, {
							default: _withCtx(() => [_createVNode(_component_v_btn, {
								color: "primary",
								onClick: loadWatchStatus,
								class: "mb-3"
							}, {
								default: _withCtx(() => [..._cache[28] || (_cache[28] = [_createTextVNode("刷新状态", -1)])]),
								_: 1
							}), watchStatus.value?.watching ? (_openBlock(), _createBlock(_component_v_alert, {
								key: 0,
								type: "success",
								variant: "tonal"
							}, {
								default: _withCtx(() => [_createTextVNode(" 监控中,已处理 " + _toDisplayString(watchStatus.value.processed) + " 个新文件 ", 1)]),
								_: 1
							})) : (_openBlock(), _createBlock(_component_v_alert, {
								key: 1,
								type: "warning",
								variant: "tonal"
							}, {
								default: _withCtx(() => [..._cache[29] || (_cache[29] = [_createTextVNode(" 当前没有在监控(去插件配置页打开\"启用自动监控新文件\"开关并保存) ", -1)])]),
								_: 1
							}))]),
							_: 1
						})
					]),
					_: 1
				}, 8, ["modelValue"])
			]);
		};
	}
});
//#endregion
export { AppPage_default as default };
