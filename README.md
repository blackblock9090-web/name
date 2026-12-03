# Ghost Apartment

이 저장소의 `ghost_apartment-0.2.0.jar`는 Minecraft Java 1.20.1용 Forge 모드다. 아래 빌드 도구는 공개된 0.2.0 JAR에 레벨2·레벨3 강화를 추가한다. 게임 실행 환경은 Forge 47.4.0과 Java 17을 기준으로 한다.

## 대장장이 작업대

| 형판 칸 | 베이스 칸 | 재료 칸 | 결과 |
| --- | --- | --- | --- |
| 레벨2 고스트볼 강화 형판 (더블 X 무늬) | 고스트볼 X | 고스트석 | 고스트볼 더블 X |
| 레벨3 고스트볼 강화 형판 (Z 무늬) | 고스트볼 X | 고스트석 | 고스트볼 Z |

새 형판은 레벨1 형판과 같은 크리에이티브 탭에 표시된다. 생존에서 형판을 얻는 방법은 별도로 정해야 한다.

## 빌드

JDK 17 이상, Python 3.10 이상과 Pillow, ASM Core와 ASM Tree 9.8 JAR가 필요하다. 레벨2에는 두 번째 사진, 레벨3에는 첫 번째 사진에 해당하는 정사각형 PNG를 사용한다. 빌드할 때 64×64로 변환된다.

```sh
python tools/build_upgrade_jar.py \
  --base ghost_apartment-0.2.0.jar \
  --output ghost_apartment-0.2.0-smithing.jar \
  --level-two level-two.png \
  --level-three level-three.png \
  --double-x-color "${double_x_color}" \
  --z-color "${z_color}" \
  --asm-classpath "asm-9.8.jar:asm-tree-9.8.jar"
```

`double_x_color`와 `z_color`에는 각각 `blue` 또는 `red`를 지정한다. Windows에서는 클래스패스의 두 JAR 경로를 세미콜론으로 구분한다. 빌드한 JAR를 쓸 때는 프로필의 `mods` 폴더에서 기존 0.2.0 JAR를 교체한다.
