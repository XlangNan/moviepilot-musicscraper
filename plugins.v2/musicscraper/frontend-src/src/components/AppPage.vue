<script setup lang="ts">
import { ref, inject, onMounted } from 'vue'

const props = defineProps({
  api: { type: Object, default: () => ({}) },
  nativeSubscribe: { type: Function, default: null },
  navKey: { type: String, default: 'main' },
  pluginId: { type: String, default: '' },
})
const emit = defineEmits(['action'])

interface HostToast {
  error(message: string): unknown
  info(message: string): unknown
  success(message: string): unknown
  warning(message: string): unknown
}
const toast = inject<HostToast | null>('moviepilot:toast', null)

const tab = ref('playlists')

function apiGet(path: string, params?: Record<string, any>) {
  return props.api.get(`plugin/MusicScraper/${path}`, { params })
}
function apiPost(path: string, data?: Record<string, any>) {
  return props.api.post(`plugin/MusicScraper/${path}`, data)
}
function showError(e: any) {
  const msg = e?.response?.data?.message || e?.message || String(e)
  toast?.error(msg)
}

// ---------------------------------------------------------------------
// 歌单同步
// ---------------------------------------------------------------------
const playlists = ref<any[]>([])
const selectedPlaylists = ref<string[]>([])
const playlistsLoading = ref(false)
const dryRun = ref(true)
const syncResults = ref<any[]>([])

async function loadPlaylists() {
  playlistsLoading.value = true
  try {
    const res = await apiGet('playlists')
    if (res?.success) {
      playlists.value = res.playlists
    } else {
      toast?.error(res?.message || '获取歌单失败')
    }
  } catch (e) {
    showError(e)
  } finally {
    playlistsLoading.value = false
  }
}

async function syncSelectedPlaylists() {
  if (selectedPlaylists.value.length === 0) {
    toast?.warning('请至少勾选一个歌单')
    return
  }
  try {
    const res = await apiPost('sync_playlists', { playlist_ids: selectedPlaylists.value, dry_run: dryRun.value })
    syncResults.value = res?.playlists || []
    toast?.success(dryRun.value ? '预览完成' : '同步完成')
  } catch (e) {
    showError(e)
  }
}

// ---------------------------------------------------------------------
// 歌手头像
// ---------------------------------------------------------------------
const artists = ref<any[]>([])
const artistsLoading = ref(false)
const artistOnlyMissing = ref(true)
const artistNameFilter = ref('')
const artistCandidates = ref<Record<string, any[]>>({})
const artistSearchingId = ref<string | null>(null)

async function loadArtists() {
  artistsLoading.value = true
  try {
    const res = await apiGet('artists')
    if (res?.success) {
      artists.value = res.artists
    } else {
      toast?.error(res?.message || '获取歌手列表失败')
    }
  } catch (e) {
    showError(e)
  } finally {
    artistsLoading.value = false
  }
}

function visibleArtists() {
  return artists.value.filter(a => {
    if (artistOnlyMissing.value && a.hasImage) return false
    if (artistNameFilter.value && !a.name.includes(artistNameFilter.value)) return false
    return true
  })
}

async function searchArtist(artist: any) {
  artistSearchingId.value = artist.id
  try {
    const res = await apiGet('artist_search', { name: artist.name })
    if (res?.success) {
      artistCandidates.value = { ...artistCandidates.value, [artist.id]: res.artists }
    } else {
      toast?.error(res?.message || '搜索失败')
    }
  } catch (e) {
    showError(e)
  }
}

async function saveArtistImage(artist: any, candidate: any) {
  try {
    const res = await apiPost('artist_image_save', { artist_name: artist.name, image_url: candidate.imageUrl })
    if (res?.success) {
      artist.hasImage = true
      toast?.success('保存成功')
      delete artistCandidates.value[artist.id]
    } else {
      toast?.error(res?.message || '保存失败')
    }
  } catch (e) {
    showError(e)
  }
}

// ---------------------------------------------------------------------
// 封面/歌词刮削
// ---------------------------------------------------------------------
const scanSubDir = ref('')
const scanCover = ref(true)
const scanLyrics = ref(true)
const scanOverwrite = ref(false)
const scanRunning = ref(false)
const scanResult = ref<any>(null)
const needManual = ref<any[]>([])

async function runScan() {
  scanRunning.value = true
  scanResult.value = null
  try {
    const res = await apiPost('scan', {
      sub_dir: scanSubDir.value,
      cover: scanCover.value,
      lyrics: scanLyrics.value,
      overwrite: scanOverwrite.value,
    })
    if (res?.success) {
      scanResult.value = res
      needManual.value = [] // scan 接口目前只返回统计,人工确认列表走 need_manual 持久化数据,这里先留空,可扩展为读取插件数据
      toast?.success(`扫描完成:处理 ${res.processed} 首`)
    } else {
      toast?.error(res?.message || '扫描失败')
    }
  } catch (e) {
    showError(e)
  } finally {
    scanRunning.value = false
  }
}

// 单曲手动搜索(不依赖 scan 结果,可以直接对某个路径操作)
const manualPath = ref('')
const manualSource = ref('netease')
const manualKeyword = ref('')
const manualCandidates = ref<any[]>([])
const manualSearching = ref(false)

async function searchManualSong() {
  if (!manualKeyword.value) {
    toast?.warning('请输入搜索关键词')
    return
  }
  manualSearching.value = true
  try {
    const res = await apiGet('song_search', { source: manualSource.value, keyword: manualKeyword.value })
    if (res?.success) {
      manualCandidates.value = res.songs
    } else {
      toast?.error(res?.message || '搜索失败')
    }
  } catch (e) {
    showError(e)
  } finally {
    manualSearching.value = false
  }
}

async function applyManualCandidate(candidate: any) {
  if (!manualPath.value) {
    toast?.warning('请先填写文件绝对路径')
    return
  }
  try {
    const res = await apiPost('scrape_song', {
      path: manualPath.value,
      candidate,
      cover: scanCover.value,
      lyrics: scanLyrics.value,
    })
    if (res?.success) {
      toast?.success(`已应用(封面${res.coverDone ? '✓' : '✗'} 歌词${res.lyricDone ? '✓' : '✗'})`)
    } else {
      toast?.error(res?.message || '应用失败')
    }
  } catch (e) {
    showError(e)
  }
}

// ---------------------------------------------------------------------
// 自动监控状态
// ---------------------------------------------------------------------
const watchStatus = ref<any>(null)

async function loadWatchStatus() {
  try {
    watchStatus.value = await apiGet('watch_status')
  } catch (e) {
    showError(e)
  }
}

onMounted(() => {
  loadWatchStatus()
})
</script>

<template>
  <div class="pa-4">
    <div class="text-h6 mb-4">网易云音乐库工具箱</div>

    <v-tabs v-model="tab" color="primary">
      <v-tab value="playlists">歌单同步</v-tab>
      <v-tab value="artists">歌手头像</v-tab>
      <v-tab value="scrape">封面/歌词刮削</v-tab>
      <v-tab value="watch">自动监控</v-tab>
    </v-tabs>

    <v-window v-model="tab" class="mt-4">
      <!-- ============ 歌单同步 ============ -->
      <v-window-item value="playlists">
        <div class="d-flex ga-2 align-center mb-3">
          <v-btn color="primary" :loading="playlistsLoading" @click="loadPlaylists">加载我的歌单</v-btn>
          <v-switch v-model="dryRun" label="仅预览(不创建播放列表)" hide-details density="compact" />
          <v-spacer />
          <v-btn color="secondary" @click="syncSelectedPlaylists">同步选中的歌单</v-btn>
        </div>

        <v-table v-if="playlists.length">
          <thead>
            <tr>
              <th style="width: 40px"></th>
              <th>歌单名</th>
              <th>曲目数</th>
              <th>类型</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in playlists" :key="p.id">
              <td>
                <v-checkbox-btn :model-value="selectedPlaylists.includes(String(p.id))"
                  @update:model-value="(v: boolean) => {
                    if (v) selectedPlaylists.push(String(p.id))
                    else selectedPlaylists = selectedPlaylists.filter(id => id !== String(p.id))
                  }" />
              </td>
              <td>{{ p.name }}</td>
              <td>{{ p.trackCount }}</td>
              <td>{{ p.mine ? '创建' : '收藏' }}</td>
            </tr>
          </tbody>
        </v-table>
        <v-alert v-else type="info" variant="tonal">点上面按钮加载歌单列表</v-alert>

        <div v-if="syncResults.length" class="mt-4">
          <div class="text-subtitle-1 mb-2">同步结果</div>
          <v-table>
            <thead>
              <tr>
                <th>歌单</th><th>总曲目</th><th>已匹配</th><th>状态</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in syncResults" :key="r.playlistId">
                <td>{{ r.playlistName || r.playlistId }}</td>
                <td>{{ r.total ?? '-' }}</td>
                <td>{{ r.matchedCount ?? '-' }}</td>
                <td>{{ r.error ? ('出错: ' + r.error) : (r.dryRun ? '预览' : (r.created ? '已创建' : '未创建')) }}</td>
              </tr>
            </tbody>
          </v-table>
        </div>
      </v-window-item>

      <!-- ============ 歌手头像 ============ -->
      <v-window-item value="artists">
        <div class="d-flex ga-2 align-center mb-3 flex-wrap">
          <v-btn color="primary" :loading="artistsLoading" @click="loadArtists">加载歌手列表</v-btn>
          <v-text-field v-model="artistNameFilter" label="按名字过滤" density="compact" hide-details style="max-width: 220px" />
          <v-switch v-model="artistOnlyMissing" label="只看未保存的" hide-details density="compact" />
        </div>

        <div v-for="artist in visibleArtists()" :key="artist.id" class="mb-2">
          <div class="d-flex align-center ga-3">
            <span class="flex-grow-1">{{ artist.name }} <span class="text-medium-emphasis">({{ artist.albumCount }} 张专辑)</span></span>
            <v-chip size="small" :color="artist.hasImage ? 'success' : 'warning'">{{ artist.hasImage ? '已保存' : '未保存' }}</v-chip>
            <v-btn size="small" variant="text" @click="searchArtist(artist)">搜索头像</v-btn>
          </div>
          <div v-if="artistCandidates[artist.id]" class="d-flex ga-2 flex-wrap mt-2 mb-2">
            <v-card v-for="c in artistCandidates[artist.id]" :key="c.id" width="90" class="pa-1 text-center"
              style="cursor: pointer" @click="saveArtistImage(artist, c)">
              <v-img :src="c.imageUrl" width="64" height="64" class="mx-auto rounded-circle" cover />
              <div class="text-caption mt-1">{{ c.name }}</div>
            </v-card>
          </div>
          <v-divider class="mt-2" />
        </div>
      </v-window-item>

      <!-- ============ 封面/歌词刮削 ============ -->
      <v-window-item value="scrape">
        <v-alert type="warning" variant="tonal" class="mb-3">会直接修改音频文件,正式批量跑之前请先备份</v-alert>

        <v-row>
          <v-col cols="12" md="4">
            <v-text-field v-model="scanSubDir" label="扫描子目录(留空=全部)" density="compact" />
          </v-col>
          <v-col cols="12" md="2">
            <v-switch v-model="scanCover" label="刮封面" density="compact" hide-details />
          </v-col>
          <v-col cols="12" md="2">
            <v-switch v-model="scanLyrics" label="刮歌词" density="compact" hide-details />
          </v-col>
          <v-col cols="12" md="2">
            <v-switch v-model="scanOverwrite" label="覆盖已有" density="compact" hide-details />
          </v-col>
          <v-col cols="12" md="2">
            <v-btn color="primary" :loading="scanRunning" block @click="runScan">开始扫描</v-btn>
          </v-col>
        </v-row>

        <v-alert v-if="scanResult" type="success" variant="tonal" class="mt-2">
          处理 {{ scanResult.processed }} 首 · 封面成功 {{ scanResult.savedCover }} · 歌词成功 {{ scanResult.savedLyric }}
          · 跳过 {{ scanResult.skipped }} · 需人工确认 {{ scanResult.needManualCount }} · 出错 {{ scanResult.errors?.length || 0 }}
        </v-alert>

        <v-divider class="my-4" />

        <div class="text-subtitle-1 mb-2">单曲手动搜索确认</div>
        <v-row>
          <v-col cols="12" md="4">
            <v-text-field v-model="manualPath" label="歌曲文件绝对路径" density="compact" />
          </v-col>
          <v-col cols="12" md="3">
            <v-select v-model="manualSource" :items="[
              { title: '网易云', value: 'netease' },
              { title: 'QQ音乐', value: 'tencent' },
              { title: '酷我音乐', value: 'kuwo' },
            ]" item-title="title" item-value="value" label="来源" density="compact" />
          </v-col>
          <v-col cols="12" md="3">
            <v-text-field v-model="manualKeyword" label="搜索关键词(歌名 歌手)" density="compact" />
          </v-col>
          <v-col cols="12" md="2">
            <v-btn color="primary" :loading="manualSearching" block @click="searchManualSong">搜索</v-btn>
          </v-col>
        </v-row>

        <div class="d-flex ga-2 flex-wrap mt-2">
          <v-card v-for="(c, idx) in manualCandidates" :key="idx" width="110" class="pa-2 text-center"
            style="cursor: pointer" @click="applyManualCandidate(c)">
            <v-img v-if="c.picUrl" :src="c.picUrl" width="70" height="70" class="mx-auto" cover />
            <div class="text-caption mt-1">{{ c.name }}</div>
            <div class="text-caption text-medium-emphasis">{{ (c.artists || []).join('/') }}</div>
          </v-card>
        </div>
      </v-window-item>

      <!-- ============ 自动监控状态 ============ -->
      <v-window-item value="watch">
        <v-btn color="primary" @click="loadWatchStatus" class="mb-3">刷新状态</v-btn>
        <v-alert v-if="watchStatus?.watching" type="success" variant="tonal">
          监控中,已处理 {{ watchStatus.processed }} 个新文件
        </v-alert>
        <v-alert v-else type="warning" variant="tonal">
          当前没有在监控(去插件配置页打开"启用自动监控新文件"开关并保存)
        </v-alert>
      </v-window-item>
    </v-window>
  </div>
</template>
