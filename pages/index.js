import React from "react";
import Head from "next/head";

import { getMenu } from "../lib/node/api";

import Layout from "../components/layouts/globalTemplate";
import Footer from "../components/navigation/footer";

import SideBar from "../components/navigation/sideBar";
import ArrowLinkContainer from "../components/navigation/arrowLinkContainer";
import ArrowLink from "../components/navigation/arrowLink";

import SocialCallouts from "../components/utilities/socialCallout";
import Spacer from "../components/utilities/spacer";

import SummaryTiles from "../components/summaryTiles";

import NewsContainer from "../components/layouts/newsContainer";
import InlineCalloutContainer from "../components/layouts/inlineCalloutContainer";
import TileContainer from "../components/layouts/tileContainer";
import RefCard from "../components/blocks/refCard";

import { H1, H2 } from "../components/blocks/headers";
import NewsFeed from "../components/blocks/newsFeed";
import Button from "../components/blocks/button";
import InlineCallout from "../components/blocks/inlineCallout";
import NoteSplit from "../components/blocks/noteSplit";

import styles from "../components/layouts/container.module.css";

const HOME_DESCRIPTION =
  "Streamlit is the open-source Python framework for data apps and dashboards, made for people and agents, in code your team can read.";

export default function Home({ window, menu }) {
  const description = HOME_DESCRIPTION;

  return (
    <Layout window={window}>
      <Head>
        <title>Streamlit documentation</title>
        <link rel="icon" href="/favicon.svg" />
        <link rel="alternate icon" href="/favicon32.ico" />
        <meta name="theme-color" content="#ffffff" />
        <link
          rel="canonical"
          href={`https://${process.env.NEXT_PUBLIC_HOSTNAME}`}
        />
        <meta content="Streamlit Docs" property="og:title" />
        <meta content="Streamlit Docs" name="twitter:title" />
        {description && (
          <React.Fragment>
            <meta content={description} name="description" />
            <meta content={description} property="og:description" />
            <meta content={description} name="twitter:description" />
          </React.Fragment>
        )}
        <meta property="og:type" content="website" />
        <meta property="og:url" content="https://docs.streamlit.io/" />
        <meta content="summary_large_image" name="twitter:card" />
        <meta
          property="og:image"
          content={`https://${process.env.NEXT_PUBLIC_HOSTNAME}/sharing-image-facebook.jpg`}
        />
        <meta
          name="twitter:image"
          content={`https://${process.env.NEXT_PUBLIC_HOSTNAME}/sharing-image-twitter.jpg`}
        />
      </Head>
      <section className={styles.Container}>
        <SideBar menu={menu} slug={[]} />
        <section className={styles.InnerContainer}>
          <article>
            <H1>Streamlit documentation</H1>
            <p>
              <a href="https://www.streamlit.io">Streamlit</a> is the
              open-source, agent-native data app framework. Turn your data into
              interactive apps and dashboards, written in plain Python by you or
              your coding agent. There's no frontend or API layer to write:
              Streamlit handles the interface, state, caching, sign-in, theming,
              and upgrades.
            </p>

            <Spacer size="2rem" />

            <SummaryTiles />

            {/* <H2 className='no-b-m'>What's new</H2>

            <TileContainer>
              <Tile size="half" background="unset" color="unset" dark={{ background: "unset", color: 'white', border_color: 'gray-90' }} border_color="gray-40" img="/logo.svg" title="Feature title" text="Lorem ipsum dolor sit amet, consectetur adipiscing elit. Eleifend a facilisis sagittis, vitae nibh massa in facilisis et. Pretium eget non cursus purus tempus porta sodales." link="/tutorials/get-started" />
              <Tile size="half" background="unset" color="unset" dark={{ background: "unset", color: 'white', border_color: 'gray-90' }} border_color="gray-40" icon="visibility" title="Feature title" text="Lorem ipsum dolor sit amet, consectetur adipiscing elit. Eleifend a facilisis sagittis, vitae nibh massa in facilisis et. Pretium eget non cursus purus tempus porta sodales." link="/tutorials/get-started" />
              <Tile size="half" background="unset" color="unset" dark={{ background: "unset", color: 'white', border_color: 'gray-90' }} border_color="gray-40" icon="edit" title="Feature title" text="Lorem ipsum dolor sit amet, consectetur adipiscing elit. Eleifend a facilisis sagittis, vitae nibh massa in facilisis et. Pretium eget non cursus purus tempus porta sodales." link="/tutorials/get-started" />
              <Tile size="half" background="unset" color="unset" dark={{ background: "unset", color: 'white', border_color: 'gray-90' }} border_color="gray-40" img="/logo.svg" title="Feature title" text="Lorem ipsum dolor sit amet, consectetur adipiscing elit. Eleifend a facilisis sagittis, vitae nibh massa in facilisis et. Pretium eget non cursus purus tempus porta sodales." link="/tutorials/get-started" />
            </TileContainer> */}

            <H2 className="no-b-m">
              Dashboards, forecasting, and workflow apps
            </H2>

            <TileContainer>
              <RefCard
                size="third"
                href="https://advanced-dashboard-demo.streamlit.app/"
              >
                <i className="material-icons-sharp">dashboard</i>
                <h4>Dashboards</h4>
                <p>
                  KPI dashboards with drill-down and cross-filtering, fast over
                  large data.
                </p>
              </RefCard>
              <RefCard
                size="third"
                href="https://forecasting-app-demo.streamlit.app/"
              >
                <i className="material-icons-sharp">trending_up</i>
                <h4>Forecasting apps</h4>
                <p>
                  Simulations and models with what-if levers, in Python next to
                  the data.
                </p>
              </RefCard>
              <RefCard
                size="third"
                href="https://workflow-app-demo.streamlit.app/"
              >
                <i className="material-icons-sharp">task_alt</i>
                <h4>Workflow apps</h4>
                <p>
                  Review queues, approvals, sign-offs, and writeback, with
                  editable tables and forms.
                </p>
              </RefCard>
            </TileContainer>

            <H2>How to use our docs</H2>
            <InlineCalloutContainer>
              <InlineCallout
                color="orange-70"
                icon="rocket_launch"
                bold="Get started"
                href="/get-started"
              >
                with Streamlit! Set up your development environment and learn
                the fundamental concepts, and start coding!
              </InlineCallout>
              <InlineCallout
                color="indigo-70"
                icon="smart_toy"
                bold="Build with AI agents"
                href="/develop/concepts/ai-agents"
              >
                using Streamlit's bundled agent skills. Run{" "}
                <code>streamlit skills</code> once, ask your coding agent for a
                Streamlit app, and let other agents use your app as a tool over
                MCP.
              </InlineCallout>
              <InlineCallout
                color="indigo-70"
                icon="description"
                bold="Develop"
                href="/develop"
              >
                your Streamlit app! Our API reference explains each Streamlit
                function with examples. Dive deep into all of our features with
                conceptual guides. Try out our step-by-step tutorials.
              </InlineCallout>
              <InlineCallout
                color="lightBlue-70"
                icon="cloud"
                bold="Deploy"
                href="/deploy"
              >
                your Streamlit app! Streamlit Community Cloud our free platform
                for deploying and sharing Streamlit apps. Streamlit in Snowflake
                is an enterprise-class solution where you can house your data
                and apps in one, unified, global system. Explore all your
                options!
              </InlineCallout>
              <InlineCallout
                color="darkBlue-70"
                icon="school"
                bold="Knowledge base"
                href="/knowledge-base"
              >
                is a self-serve library of tips, tricks, and articles that
                answer your questions about creating and deploying Streamlit
                apps.
              </InlineCallout>
              {/* <InlineCallout color="green-70" icon="code" bold="Cookbook" href="/cookbook">
                provides short code snippets that you can copy in for specific use cases.
              </InlineCallout>
              <InlineCallout color="red-70" icon="question_answer" bold="Support" href="/support">
                are the bread and butter of how our APIs and configuration files work and will give you short, actionable explanations of specific functions and features.
              </InlineCallout> */}
            </InlineCalloutContainer>

            <H2 className="no-b-m">What's new</H2>

            <TileContainer>
              <RefCard
                size="third"
                href="/develop/api-reference/layout/st.card?utm_source=streamlit"
              >
                <i className="material-icons-sharp">dashboard_customize</i>
                <h4>Cards for dashboards</h4>
                <p>
                  Use <code>st.card</code> for a titled panel with a header,
                  optional header controls, and a body that holds any elements.
                </p>
              </RefCard>
              <RefCard
                size="third"
                href="/develop/api-reference/widgets/st.date_input?utm_source=streamlit"
              >
                <i className="material-icons-sharp">event_available</i>
                <h4>Selectable dates</h4>
                <p>
                  Use <code>enabled_dates</code> and <code>disabled_dates</code>{" "}
                  to limit <code>st.date_input</code> to the dates you allow,
                  and <code>quick_select_options</code> to add your own presets.
                </p>
              </RefCard>
              <RefCard
                size="third"
                href="/develop/api-reference/layout/st.columns?utm_source=streamlit"
              >
                <i className="material-icons-sharp">view_column</i>
                <h4>Dividers in layouts</h4>
                <p>
                  Set <code>divider=True</code> on <code>st.columns</code> to
                  draw a line between columns, and use the <code>gap</code>{" "}
                  parameter of <code>st.divider</code> to control the space
                  around a rule.
                </p>
              </RefCard>
              <RefCard
                size="third"
                href="/develop/api-reference/layout/st.grid?utm_source=streamlit"
              >
                <i className="material-icons-sharp">grid_view</i>
                <h4>Responsive grids</h4>
                <p>
                  Use <code>st.grid</code> to lay out metric cards, galleries,
                  and dashboard panels that reflow with the available width.
                </p>
              </RefCard>
              <RefCard
                size="third"
                href="/develop/concepts/configuration/theming-customize-colors-and-borders?utm_source=streamlit#default-streamlit-colors"
              >
                <i className="material-icons-sharp">palette</i>
                <h4>Refreshed default theme</h4>
                <p>
                  The built-in light and dark themes have a warmer palette and
                  show widget and sidebar borders by default.
                </p>
              </RefCard>
              <RefCard
                size="third"
                href="/develop/api-reference/execution-flow/st.dialog?utm_source=streamlit"
              >
                <i className="material-icons-sharp">view_sidebar</i>
                <h4>Side drawer dialogs</h4>
                <p>
                  Set <code>position="left"</code> or{" "}
                  <code>position="right"</code> on <code>st.dialog</code> to
                  open it as a full-height side drawer.
                </p>
              </RefCard>
            </TileContainer>

            <H2 className="no-b-m">Latest blog posts</H2>

            <NewsContainer>
              <NewsFeed />

              <Button link="https://blog.streamlit.io/" target="_blank">
                View all updates
              </Button>
            </NewsContainer>

            <NoteSplit
              background="gray-20"
              title="Join the community"
              copy="Streamlit is more than just a way to make data apps, it's also a community of creators that share their apps and ideas and help each other make their work better. Please come join us on the community forum. We love to hear your questions, ideas, and help you work through your bugs — stop by today!"
              button={{
                text: "View forum",
                link: "https://discuss.streamlit.io",
                target: "_blank",
              }}
              image="/join.png"
            />
          </article>

          <SocialCallouts />

          <ArrowLinkContainer>
            <ArrowLink link="/get-started" type="next" content="Get started" />
          </ArrowLinkContainer>
        </section>
        <Footer />
      </section>
    </Layout>
  );
}

export async function getStaticProps(context) {
  const props = {};
  props["menu"] = getMenu();

  return {
    props: props,
  };
}
