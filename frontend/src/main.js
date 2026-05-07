import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import 'element-plus/theme-chalk/display.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
import App from './App.vue'
import router from './router'
const app = createApp(App)
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}
app.use(createPinia())
app.use(router)
app.use(ElementPlus, { locale: zhCn })
app.mount('#app')


document.addEventListener('click', function (e) {
  const ripple = document.createElement('div')
  ripple.className = 'global-click-ripple'
  ripple.style.left = `${e.clientX}px`
  ripple.style.top = `${e.clientY}px`


  document.body.appendChild(ripple)


  setTimeout(() => {
    ripple.remove()
  }, 600)
})


const style = document.createElement('style')
style.innerHTML = `
.global-click-ripple {
  position: fixed;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: rgba(24, 144, 255, 0.4);
  transform: translate(-50%, -50%) scale(0);
  pointer-events: none;
  z-index: 99999;
  animation: global-ripple-anim 0.5s ease-out;
}
@keyframes global-ripple-anim {
  to {
    transform: translate(-50%, -50%) scale(4);
    opacity: 0;
  }
}
`
document.head.appendChild(style)
