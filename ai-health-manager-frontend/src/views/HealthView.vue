<template>
  <div class="health-view">
    <h1>健康档案</h1>
    <p>功能开发中...</p>
    <router-link to="/">返回聊天</router-link>
  </div>
</template>

<style scoped lang="scss">
.health-view {
  padding: 40px;
  text-align: center;

  h1 {
    color: #667eea;
    margin-bottom: 20px;
  }

  a {
    display: inline-block;
    margin-top: 20px;
    color: #667eea;
    text-decoration: none;

    &:hover {
      text-decoration: underline;
    }
  }
}
</style>
