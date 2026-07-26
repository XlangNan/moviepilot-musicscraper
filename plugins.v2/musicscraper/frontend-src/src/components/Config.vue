<script setup lang="ts">
import { ref, inject } from 'vue'

const props = defineProps({
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
})
const emit = defineEmits(['save', 'close', 'switch'])

interface HostToast {
  error(message: string): unknown
  info(message: string): unknown
  success(message: string): unknown
  warning(message: string): unknown
}
const toast = inject<HostToast | null>('moviepilot:toast', null)

const config = ref({
  enabled: false,
  watch_enabled: false,
  netease_base: '',
  meting_base: '',
  netease_uid: '',
  music_library_dir: '',
  watch_subdir: '',
  navidrome_url: '',
  navidrome_username: '',
  navidrome_password: '',
  watch_cover: true,
  watch_lyrics: true,
  ...props.initialConfig,
})

function saveConfig() {
  emit('save', config.value)
  toast?.success('配置已保存')
}
</script>

<template>
  <div class="pa-4">
    <v-row>
      <v-col cols="12" md="4">
        <v-switch v-model="config.enabled" label="启用插件" color="primary" />
      </v-col>
      <v-col cols="12" md="4">
        <v-switch v-model="config.watch_enabled" label="启用自动监控新文件" color="primary" />
      </v-col>
    </v-row>

    <v-row>
      <v-col cols="12" md="6">
        <v-text-field v-model="config.netease_base" label="网易云 API 代理地址" placeholder="http://netease-api:3000" />
      </v-col>
      <v-col cols="12" md="6">
        <v-text-field v-model="config.meting_base" label="Meting API 地址(QQ音乐/酷我音乐,可留空)" placeholder="http://meting-api:80" />
      </v-col>
    </v-row>

    <v-row>
      <v-col cols="12" md="4">
        <v-text-field v-model="config.netease_uid" label="你的网易云 UID(用于歌单同步)" />
      </v-col>
      <v-col cols="12" md="4">
        <v-text-field v-model="config.music_library_dir" label="音乐库根目录(容器内路径)" placeholder="/music" />
      </v-col>
      <v-col cols="12" md="4">
        <v-text-field v-model="config.watch_subdir" label="监控子目录(相对根目录,留空=全部)" />
      </v-col>
    </v-row>

    <v-row>
      <v-col cols="12" md="4">
        <v-text-field v-model="config.navidrome_url" label="Navidrome 地址" placeholder="https://music.example.com:9443" />
      </v-col>
      <v-col cols="12" md="4">
        <v-text-field v-model="config.navidrome_username" label="Navidrome 用户名" />
      </v-col>
      <v-col cols="12" md="4">
        <v-text-field v-model="config.navidrome_password" label="Navidrome 密码" type="password" />
      </v-col>
    </v-row>

    <v-row>
      <v-col cols="12" md="6">
        <v-switch v-model="config.watch_cover" label="自动监控:刮封面" color="primary" />
      </v-col>
      <v-col cols="12" md="6">
        <v-switch v-model="config.watch_lyrics" label="自动监控:刮歌词" color="primary" />
      </v-col>
    </v-row>

    <v-alert type="info" variant="tonal" class="mt-2">
      歌单同步/歌手头像需要 Navidrome 配置;封面/歌词刮削和自动监控只需要音乐库路径,和 Navidrome 无关。
      保存后点插件卡片进入详情页,可以看到完整的操作界面(勾选歌单、搜索歌手头像、手动确认封面歌词等)。
    </v-alert>

    <div class="d-flex ga-2 mt-4">
      <v-btn color="primary" @click="saveConfig">保存配置</v-btn>
      <v-btn variant="text" @click="emit('switch')">查看详情页</v-btn>
      <v-btn variant="text" @click="emit('close')">关闭</v-btn>
    </div>
  </div>
</template>
