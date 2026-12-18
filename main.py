idx = np.nonzero(lvl >= 0.9)[0]
        order = idx[np.argsort(dep[idx], kind="stable")]
        lv = np.clip(lvl[order], 0, NLV - 0.01).astype(np.int64)
        ab = np.clip(np.rint(((self.Ang[order] + self.rot_jit[order] + 90.0) % 180.0 - 90.0) / ANG_STEP)
                     .astype(np.int64) + ANG_ZERO, 0, NA - 1)
        ab = np.where(self.single[order], ANG_ZERO, ab)
        keys = ((((self.tok[order] * NSZ + self.size[order]) * NPAL + self.pal[order]) * NLV + lv) * NA + ab).tolist()
        xs = np.rint(px[order]).astype(np.int64).tolist()
        ys = np.rint(py[order]).astype(np.int64).tolist()

        gl = self.glyphs
        cache_get = gl.cache.get
        budget = 220
        batch = []
        for k, x, y in zip(keys, xs, ys):
            s = cache_get(k)
            if s is None:
                if budget <= 0:
                    continue
                budget -= 1
                s = gl.make(k)
            batch.append((s, (x - (s.get_width() >> 1), y - (s.get_height() >> 1))))
        if hasattr(scene, "fblits"):
            scene.fblits(batch)
        else:
            scene.blits(batch, False)

        self.update_sparkles(dt, ov, px, py, lvl)
        self.draw_sparkles(scene)
        apply_glow(scene, GLOW * (0.55 + 0.45 * ov) * (0.85 + 0.15 * bloom))

        a = float(smoothstep((T - T_TEXT) / 3.0))
        if a > 0.003:
            self.text_surf.set_alpha(int(255 * a))
            scene.blit(self.text_surf, ((VW - self.text_surf.get_width()) // 2, 752))


_glow_state = {"frame": 0, "surf": None}


def apply_glow(scene, strength):
    if strength <= 0.02:
        return
    st = _glow_state
    if st["surf"] is None or st["frame"] % 2 == 0:
        small = pygame.transform.smoothscale(scene, (VW // 5, VH // 5))
        tiny = pygame.transform.smoothscale(small, (VW // 16, VH // 16))
        wide = pygame.transform.smoothscale(tiny, small.get_size())
        k = int(min(255, 255 * 0.40 * strength))
        small.fill((k, k, k), special_flags=pygame.BLEND_RGB_MULT)
        k2 = int(min(255, 255 * 0.60 * strength))
        wide.fill((k2, k2, k2), special_flags=pygame.BLEND_RGB_MULT)
        small.blit(wide, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        wide2 = wide.copy()
        small.blit(wide2, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        st["surf"] = pygame.transform.smoothscale(small, (VW, VH))
    st["frame"] += 1
    scene.blit(st["surf"], (0, 0), special_flags=pygame.BLEND_RGB_ADD)


def present(scene, screen):
    ww, wh = screen.get_size()
    if (ww, wh) == (VW, VH):
        screen.blit(scene, (0, 0))
        return
    k = min(ww / VW, wh / VH)
    tw, th = max(1, int(VW * k)), max(1, int(VH * k))
    screen.fill(BG)
    screen.blit(pygame.transform.smoothscale(scene, (tw, th)), ((ww - tw) // 2, (wh - th) // 2))


def main():
    pygame.init()
    pygame.display.set_caption("Rosa en Python")
    pygame.display.set_mode(WINDOW_SIZE, pygame.RESIZABLE)
    clock = pygame.time.Clock()
    scene = pygame.Surface((VW, VH)).convert()
    world = World()

    T = 0.0
    paused = False
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    T = 0.0
                    world.reset_time()
                elif event.key == pygame.K_r:
                    world.build()
                    T = 0.0
                elif event.key == pygame.K_p:
                    paused = not paused
        step = 0.0 if paused else dt * SPEED
        T += step
        world.render(scene, T, step)
        present(scene, pygame.display.get_surface())
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if name == "main":
    main()
