# Ghost Apartment

Minecraft Java 1.20.1, Forge 47.4.0, Java 17용 팬 모드다. 강화 기능을 사용하려면 [강화 버전 JAR](./ghost_apartment-0.2.0-smithing.jar)로 프로필의 기존 0.2.0 JAR를 교체한다.

## 대장장이 작업대

| 형판 칸 | 베이스 칸 | 재료 칸 | 결과 |
| --- | --- | --- | --- |
| 레벨2 고스트볼 강화 형판 (더블 X 무늬) | 고스트볼 X | 고스트석 | 빨간 고스트볼 더블 X |
| 레벨3 고스트볼 강화 형판 (Z 무늬) | 고스트볼 X | 고스트석 | 빨간 고스트볼 Z |

형판 텍스처는 제공된 이미지를 참고해 64×64 PNG로 만들었다. 새 형판은 레벨1 형판과 같은 크리에이티브 탭에 표시된다. 생존에서 형판을 얻는 방법은 아직 정해지지 않았다.

## 빌드

저장소의 `ghost_apartment-0.2.0.jar`를 바탕으로 강화 버전을 빌드한다. JDK 17 이상, Python 3.10 이상, ASM Core 및 ASM Tree 9.8 JAR가 필요하다.

```sh
python tools/build_upgrade_jar.py \
  --base ghost_apartment-0.2.0.jar \
  --output ghost_apartment-0.2.0-smithing.jar \
  --asm-classpath "asm-9.8.jar:asm-tree-9.8.jar"
```

Windows에서는 클래스패스의 두 JAR 경로를 세미콜론으로 구분한다.
